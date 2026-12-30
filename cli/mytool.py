#!/usr/bin/env python3
"""mytool - 一个 Python CLI 示例"""

import argparse
import logging
import sys
from pathlib import Path
import requests
from openai import OpenAI
import json
from datetime import date, datetime
import base64

BASE_URL = "http://127.0.0.1:8069/json/2"

__version__ = "0.1.0"

logger = logging.getLogger("mytool")
BASE_URL = "http://127.0.0.1:8069/json/2"

API_KEY = "6f8bee06e59efc8e279c5ca80141a3d7a4457e3c_oak"  # get it from a secure location
xodoodb= "odoo"
headers = {
    "Authorization": f"bearer {API_KEY}",
    "X-Odoo-Database": xodoodb,
    "User-Agent": "mysoftware " + requests.utils.default_user_agent(),
}
# ========================上面是参数表，下面功能表＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝=====================
def odoo_step1():

    res_search = requests.post(
        f"{BASE_URL}/hr.udfcategory/search",
        headers=headers,
        json={
            "context": {"lang": "en_US"},
            "domain": [
                ("tp", "=", "培训考核类"),
                # ("is_company", "=", True),
            ],
        },
    )
    res_search.raise_for_status()
    ids = res_search.json()
    # print(ids)

    res_read = requests.post(
        f"{BASE_URL}/hr.udfcategory/read",
        headers=headers,
        json={
            "ids": ids,
            "context": {"lang": "en_US"},
            "fields": ["name","code"],
        }
    )
    res_read.raise_for_status()
    names = res_read.json()
    # print(names)
    return names
# ====================================ai function=====================
def odoo_save(emp_name,emp_date,emp_score,code,pdffile):
    
    res_search = requests.post(
    f"{BASE_URL}/hr.employee/search",
    headers=headers,
    json={
        "context": {"lang": "en_US"},
        "limit": 1,            # 只返回 1 条

        "domain": [
            ("name", "=", emp_name),
            # ("is_company", "=", True),
        ],
    },
    )
    res_search.raise_for_status()
    empids = res_search.json()
    # ＝＝＝＝＝＝＝＝＝下面是查询考试分类信息＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
    res_search = requests.post(
    f"{BASE_URL}/hr.udfcategory/search",
    headers=headers,
    json={
        "context": {"lang": "en_US"},
        "limit": 1,            # 只返回 1 条

        "domain": [
            ("code", "=", code),
            # ("is_company", "=", True),
        ],
    },
    )
    res_search.raise_for_status()
    typeids = res_search.json()
    # ＝＝＝＝＝＝＝＝＝下面是查询考试分类信息＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
    if not isinstance(emp_score, (int, float)):
        emp_score = 0
    if not isinstance(emp_date, (date, datetime)):
        emp_date =  datetime.now()
    str_submit_date = emp_date.strftime("%Y-%m-%d %H:%M:%S")

    print("test:======================:",emp_name,emp_date,type(emp_date),emp_score,code,empids,typeids)
    # 2. 读取文件并 Base64 编码
    with open(pdffile, "rb") as f:
        file_content = f.read()
        file_b64 = base64.b64encode(file_content).decode("utf-8")

    val ={
                    "cate_id": typeids[0],
                    "score": emp_score,
                    "employee_id":empids[0],
                    "date_start":str_submit_date,
                    "certificate_file":file_b64

                }
    print(val)
    if empids and typeids:
        # print(ids)
        res_create = requests.post(
            f"{BASE_URL}/hr.resume.lineext/create",
            headers=headers,
            json={
            "vals_list": [val
                
            ],
            "context": {"lang": "en_US"},
        }
        )
        print(res_create.json())
        if res_create:
            print(f"创建的信息：{res_create.json()}")
    else:
        print(f"下面的信息没有查询相关信息：{emp_name},{code}")
   
def ai_ocr(filepdf):
    # ocr:以下列格式返回，{"name":姓名，“date”：日期，"score":成绩}
    client = OpenAI(api_key="sk-99658047b0574214b8e29921e25f8c10", base_url="https://api.deepseek.com")
    with open(filepdf, "rb") as f:
        uploaded = client.files.create(
            file=f,
            purpose="text_recognition"  # 只提取文字，不解析图片
        )
        if uploaded:
            print("============1")
        
            response = client.chat.completions.create(
                model="deepseek-flash",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": '从文件中提取信息，严格按以下 JSON 格式返回：{"name": 姓名, "date": 日期, "score": 成绩}'
                            },
                            {
                                "type": "file",
                                "file_id": uploaded.id   # ✅ 直接放 file_id，不要嵌套 file 对象
                            }
                        ]
                    }
                ]
            )


            ocrtxt = (response.choices[0].message.content)
            print(ocrtxt)
        
            return  ocrtxt





# ---------- 业务函数 ----------
def cmd_init(args):
    """init 子命令：在当前目录新建指定名称的目录"""
    pathdata = odoo_step1()
    print(pathdata)
    if not pathdata:
        logger.error("没有可选数据")
        return 1
        # 1. 生成菜单
    print("请选择要创建的目录：")
    for idx, item in enumerate(pathdata, start=1):
        print(f"  {idx}. {item['name']} ({item['code']})")

    # 2. 读取选择，带校验和重试
    while True:
        raw = input(f"请输入序号 [1-{len(pathdata)}]（直接回车取消）: ").strip()
        if not raw:
            print("已取消")
            return 0
        try:
            choice = int(raw)
        except ValueError:
            print("输入无效，请输入数字序号")
            continue
        if 1 <= choice <= len(pathdata):
            selected = pathdata[choice - 1]
            break
        print(f"序号超出范围，请输入 1-{len(pathdata)}")
    # 3. 拼接目录名 name_code
    dirname = f"{selected['name']}_{selected['code']}"
    target = Path.cwd() / dirname

    # 4. 存在则跳过，不存在则创建
    if target.exists():
        print(f"目录已存在，跳过: {target}")
        logger.info("目录已存在: %s", target)
        return 0

    target.mkdir(parents=True)
    print(f"已创建目录: {target}")
    logger.debug("init 执行完毕: %s", target)





    # target = Path.cwd() / args.dirname
    # if target.exists():
    #     logger.error("目录已存在: %s", target)
    #     return 1
    # target.mkdir(parents=True)
    # print(f"已创建目录: {target}")
    # logger.debug("init 执行完毕: %s", target)
    return 0


def cmd_upload(args):
    """upload 子命令：打印当前目录下所有文件"""
    base = Path.cwd()

    allowed = {".pdf", ".png", ".jpg"}

    # 仅当前目录第一层文件（不含子目录里的）
    files = sorted(p for p in base.iterdir() if p.is_file())
    # 按后缀过滤，大小写不敏感
    files = [p for p in files if p.suffix.lower() in allowed]

    if not files:
        print(f"当前目录下没有文件: {base}")
        return 0

    print(f"当前目录: {base}")
    print(f"共 {len(files)} 个文件：")
    pathname = base.name          # 2025年网络安全协议_20260101002
    code = pathname.rsplit("_", 1)[-1]   # 20260101002
    for p in files:
        # 显示相对路径，更清晰
        print(f"  {p.resolve()}")
        jsonaidata=ai_ocr(p.resolve())
        data = json.loads(jsonaidata)
        emp_name =data['name']
        emp_date= data["date"]
        emp_score=data["score"]
        print(emp_name,emp_date,emp_score,code)
        odoo_save(emp_name,emp_date,emp_score,code,p.resolve())





    return 0

# ---------- 参数解析 ----------
def build_parser():
    parser = argparse.ArgumentParser(
        prog="mytool",
        description="一个 Python CLI 示例工具",
        epilog="示例: mytool init wang  或  mytool -i wang",
    )
    parser.add_argument(
        "-V", "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "-v", "--verbose", action="count", default=0,
        help="增加日志详细程度（-v 为 INFO，-vv 为 DEBUG）",
    )
 
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    # init 子命令（别名 -i）


    p_init = subparsers.add_parser(
    "init",
    aliases=["-i", "-I", "--init"],
    help="在当前目录新建目录",
    )
    p_init.set_defaults(func=cmd_init)


    p_init = subparsers.add_parser(
    "upload",
    aliases=["-u", "-U", "--upload"],
    help="在当前目录上传文件",
    )
    p_init.set_defaults(func=cmd_upload)

    return parser


# ---------- 入口 ----------
def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    # 日志级别
    level = logging.WARNING
    if args.verbose == 1:
        level = logging.INFO
    elif args.verbose >= 2:
        level = logging.DEBUG
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    if not getattr(args, "command", None):
        parser.print_help()
        return 0

    try:
        return args.func(args) or 0
    except KeyboardInterrupt:
        logger.warning("用户中断")
        return 130
    except Exception as exc:  # noqa: BLE001
        logger.exception("执行失败: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())