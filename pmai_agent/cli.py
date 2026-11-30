import argparse
import json
import sqlite3
import sys
from contextlib import closing

from .city_lists import CITY_LISTS
from .batch import batch_report
from .business import BusinessPages
from .leads import STAGES, collect_business_lead, saved_leads, setup_leads
from .prospecting import prospect
from .lists import city_document, connect, entries, import_list, manual_company
from .investigation import create, report, run_to_end, setup
from .replay import Replay, demo
from .live import Models, PublicJobs, model_config, settings
from .web_jobs import WebJobs


def job_source(values, config):
    if config.get("business_search"):
        return BusinessPages(values, config)
    return WebJobs(values, config) if config.get("web_search") else PublicJobs()


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure") and not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="pmai")
    parser.add_argument("--db", default="data/app.sqlite3")
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("import-list").add_argument("pdf")
    city_import = subs.add_parser("import-city-list")
    city_import.add_argument("pdf")
    city_import.add_argument("--city", choices=CITY_LISTS, default="深圳")
    subs.add_parser("list").add_argument("document", type=int)
    subs.add_parser("demo")
    for name in ("show", "resume"):
        subs.add_parser(name).add_argument("run", type=int)
    subs.add_parser("summarize").add_argument("runs", type=int, nargs="+")
    shortlist = subs.add_parser("shortlist", help="以 JSON 读取本地求职清单")
    shortlist.add_argument("--view", choices=("all", "inbox", "new", *STAGES), default="all")
    shortlist.add_argument("--limit", type=int, default=20)
    live = subs.add_parser("investigate")
    identity = live.add_mutually_exclusive_group()
    identity.add_argument("--company")
    identity.add_argument("--company-id", type=int)
    identity.add_argument("--document", type=int)
    live.add_argument("--first-row", type=int, default=1)
    live.add_argument("--count", type=int, default=1)
    live.add_argument("--city", default="深圳")
    live.add_argument("--role", default="Agent")
    live.add_argument("--cohort", default="")
    live.add_argument("--url")
    live.add_argument("--limit", type=int, default=3)
    live.add_argument("--web-search", action="store_true", help="按公司全称查找公开中文招聘页面")
    live.add_argument("--business", action="store_true", help="查企业产品与项目，保存有业务证据的企业线索")
    discovery = subs.add_parser("prospect", help="从公开业务案例反查企业")
    discovery.add_argument("--keywords", required=True)
    discovery.add_argument("--city", default="深圳")
    discovery.add_argument("--role", default="Agent / 大模型应用 / FDE")
    discovery.add_argument("--limit", type=int, default=6)
    discovery.add_argument("--outside-roster", action="store_true", help="只保存本次比对名单以外的企业")
    subs.add_parser("review").add_argument("--port", type=int, default=8765)
    args = parser.parse_args(argv)
    try:
        if args.command == "review":
            from .review import serve
            serve(args.db, args.port)
            return 0
        with closing(connect(args.db)) as db:
            if args.command in ("import-list", "import-city-list"):
                official = CITY_LISTS[args.city] if args.command == "import-city-list" else None
                doc = import_list(db, args.pdf, official)
                result = {"document_id": doc, "rows": len(entries(db, doc))}
            elif args.command == "list":
                result = entries(db, args.document)
            elif args.command == "demo":
                result = demo(db)
            elif args.command == "summarize":
                setup(db)
                result = batch_report(db, args.runs)
            elif args.command == "shortlist":
                if not 1 <= args.limit <= 100:
                    raise ValueError("清单读取上限为 1 至 100")
                setup(db)
                setup_leads(db)
                fields = ("id", "company", "alias", "job_title", "stage", "search_terms", "run", "reason",
                          "quote", "place_quote", "source_url", "roster_label", "first_seen", "note")
                result = [{field: item[field] for field in fields}
                          for item in saved_leads(db, args.view, args.limit)]
            elif args.command == "prospect":
                result = prospect(db, settings(), city=args.city, keywords=args.keywords, role=args.role,
                                  limit=args.limit, outside_only=args.outside_roster)
            elif args.command == "investigate":
                values = settings()
                config = dict(mode="live", city=args.city, role=args.role, cohort=args.cohort,
                              url=args.url, limit=args.limit, **model_config(values))
                document = args.document
                if all(value is None for value in (document, args.company, args.company_id)):
                    official = CITY_LISTS.get(args.city)
                    document = city_document(db, official) if official else None
                    if document is None:
                        raise ValueError("该城市尚无默认名单；先 import-city-list，或手动指定企业")
                is_official = document is not None and db.execute(
                    "SELECT 1 FROM official_lists WHERE document_id=?", (document,)).fetchone() is not None
                config["business_search"] = args.business
                config["web_search"] = args.web_search or args.business or is_official
                if config["web_search"] and not values.get("DEEPSEEK_API_KEY"):
                    raise ValueError("请先配置 DEEPSEEK_API_KEY 以搜索公开中文网页")
                if not config["complex_enabled"] and not config["local_model"]:
                    raise ValueError("请先参照 .env.example 配置模型")
                if not 1 <= args.count <= 20 or args.first_row < 1 or not 1 <= args.limit <= 20:
                    raise ValueError("每批 1 至 20 家，每家 1 至 20 页，起始序号至少为 1")
                model = Models(values)
                if document is not None:
                    if args.url:
                        raise ValueError("指定岗位链接时请选择单个企业")
                    companies = [r[0] for r in db.execute(
                        "SELECT company_id FROM source_entries WHERE document_id=? AND row_no>=? "
                        "ORDER BY row_no LIMIT ?", (document, args.first_row, args.count))]
                    if not companies:
                        raise ValueError("名单所选范围为空")
                elif args.company_id is not None:
                    companies = [args.company_id]
                else:
                    companies = [manual_company(db, args.company)]
                runs = [create(db, company, config) for company in companies]
                print(f"investigation_ids={runs}", file=sys.stderr, flush=True)
                source = job_source(values, config)
                reports = []
                for run in runs:
                    record = run_to_end(db, run, source, model)
                    if args.business:
                        record["lead_id"] = collect_business_lead(db, record)
                    reports.append(record)
                result = reports if document is not None else reports[0]
            else:
                setup(db)
                result = report(db, args.run)
                if args.command == "resume":
                    if result["config"]["mode"] == "live":
                        values = settings()
                        result = run_to_end(db, args.run, job_source(values, result["config"]), Models(values))
                        if result["config"].get("business_search"):
                            result["lead_id"] = collect_business_lead(db, result)
                    else:
                        replay = Replay()
                        result = run_to_end(db, args.run, replay, replay)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, sqlite3.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0
