"""Build the portable CRAFT reviewer copy from the frozen package and neutral replay."""
from pathlib import Path
import tempfile
import json
import zipfile
import shutil
import re
import os
from freeze_craft_and_replay import ROOT, OUT, PACKAGE, read, digest, encode

OLD=ROOT/"analysis/annotation-package-2026-10-30"
CACHE=Path(tempfile.gettempdir())/"cosmit-annotation-craft-468-v1"
DEST=ROOT/"analysis/annotation-package-craft-2026-12-11"
TEMPLATE=(OLD/"candidates/D0001/review.md").read_text(encoding="utf-8")
CAMPAIGNS={
    "pilot":"ablation_pilot","comparisons":"comparison_ablation","logical-out":"logical_out",
    "unary":"unary_extension","screen34":"screen34","public78":"screen34",
    "branch49":"branch49","tf-array":"tf_array","tf-matrix-activation":"tf_matrix_activation",
    "torch-unary":"torch_unary","leads106":"leads106","remaining69":"remaining69",
}


def put(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(value,str):
        path.write_text(value,encoding="utf-8")
    else:
        path.write_bytes(encode(value))


def link(folder,path):
    return Path(os.path.relpath(path,folder)).as_posix()


def public_materials(root,code,row,batch,case):
    folder=root/"public-tests/candidates"/code
    folder.mkdir(parents=True)
    text=[f"# {code} 公开测试与适配依据","","下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。"]
    for name,leads in [("源侧",row["source_test_leads"]),("目标侧",[v for group in row["target_test_leads"].values() for v in group])]:
        text+=["",f"## {name}公开测试",""]
        for lead in leads:
            excerpt=ROOT/lead["excerpt"]
            files=[]
            for label,p in [("摘录",excerpt),("完整文件",excerpt.with_name(excerpt.name.replace("excerpt","full")))]:
                if p.is_file():
                    data=p.read_bytes()
                    target=root/"shared/public"/(digest(data)[:16]+".py")
                    if not target.exists():
                        target.parent.mkdir(exist_ok=True,parents=True)
                        target.write_bytes(data)
                    files.append(f"[{label}]({link(folder,target)})")
            text.append(f'- {lead["function"]} · '+" · ".join(files)+f' · [上游原文]({lead["url"]})')
        if not leads:
            text.append("未收录单独的公开测试摘录。可核对下方框架材料和本组程序。")
    text+=["","## 框架测试与适配检查",""]
    shared=root/"shared"
    script=shared/(CAMPAIGNS[batch]+".py")
    text.append(f"- [本批检查及输入生成代码]({link(folder,script)})")
    refbatch={"branch49":"unary","screen34":"unary","public78":"unary"}.get(batch,batch)
    for file in sorted((shared/refbatch).glob("*.py")):
        text.append(f"- [{file.name}]({link(folder,file)})")
    for lead in row["native_test_calls"][:5]:
        path=Path(lead["file"])
        if path.is_file():
            rel=path.relative_to(ROOT.parent/"frameworks")
            dst=shared/"native"/rel
            if not dst.exists():
                dst.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(path,dst)
            text.append(f'- [{lead["function"]}，第 {lead["line"]} 行]({link(folder,dst)})（调用线索，需核对适用性）')
    text+=["",f"[程序、输入与观察](../../../candidates/{code}/README.md)"]
    put(folder/"README.md","\n".join(text)+"\n")


def build(root):
    screen=read(OUT/"eligibility-screen/candidates.json")
    cases={}
    for batch,script in CAMPAIGNS.items():
        source=OUT/("ablation-"+batch)
        shared=root/"shared"
        shared.mkdir(exist_ok=True)
        shutil.copyfile(ROOT/"analysis"/("run_craft_"+script+".py"),shared/(script+".py"))
        for p in source.rglob("*.py"):
            (shared/batch).mkdir(exist_ok=True)
            shutil.copyfile(p,shared/batch/p.name)
        for c in read(source/"manifest.json")["cases"]:
            cases[c["candidate_id"]]=c
    header=(OLD/"ANNOTATIONS.md").read_text(encoding="utf-8").splitlines()
    lines=["# 468组统一标注表","","主表填写冻结输入 input_index=0 的结论。每组先阅读工作表和材料，独立判断行为与意图。补充输入另记在同一工作表第四节。详见[说明](README.md)。","",header[6],"",header[8],header[9]]
    index=[]
    with zipfile.ZipFile(PACKAGE) as z:
        for name in ["paired_runtime.py","runtime/upstream/experiments/code/shared/reverse/worker.py","runtime/upstream/baselines/fixed805_worker.py"]:
            (root/"shared"/Path(name).name).write_bytes(z.read(name))
        for n,row in enumerate(screen,1):
            code=f"C{n:04d}"
            cid=row["candidate"]
            batch=row["verified_campaign"].removeprefix("ablation-")
            case=cases[cid]
            folder=root/"candidates"/code
            folder.mkdir(parents=True)
            cache=CACHE/cid
            recordings=read(cache/"observations.json")
            assert len(recordings)==1+len(case["probes"])
            meta=json.loads(z.read(row["frozen_case"]))
            source=row["source_api"]
            target=row["target_api"] or " + ".join(v for v in row["target_calls"] if v not in ("tf.constant","tf.convert_to_tensor","torch.tensor","torch.manual_seed")) or "见目标程序"
            kind="独立程序受控配对" if cid.startswith("paired-") else meta["generator"]+" 迁移程序"
            for side,ref in meta["programs"].items():
                data=z.read(ref["path"])
                assert digest(data)==ref["sha256"]
                (folder/(side+"-operation.py")).write_bytes(data)
            item,=json.loads(z.read(row["input_manifest"]))
            args=item["arguments"]
            invocation=json.loads(z.read(args["frozen_invocation"]["path"]))
            put(folder/"frozen_case.json",invocation)
            base=args["frozen_arrays"] if "frozen_arrays" in args else args["fixture_arrays"][0]
            info=dict(candidate_id=code,original_id=cid,source_api=source,target_calls=target,source_case=row["source_case"],
                      cohort=row["cohort"],direction=row["direction"],origin=kind,upstream_commit=meta["upstream_commit"],
                      counterpart=meta.get("counterpart_case_id"),programs=meta["programs"],worksheet=f"candidates/{code}/review.md")
            index.append(info)
            put(folder/"metadata.json",info)
            put(folder/"observations.json",recordings)
            scope={k:case[k] for k in ("source_check","source_test","source_branch","public_line","public_test_line","oracle_provenance","scope","controls","axes","keepdims","roles","dtype") if k in case}
            scope.update(input_index=0,additional_indices=list(range(1,len(recordings))),binding=row["binding"],changes=item.get("changes",[]),
                         adapter=CAMPAIGNS[batch]+".py",settings=item.get("oracle_settings",{}))
            put(folder/"declared-behavior-scope.json",scope)
            inputs=[]
            evidence=["# 输入和双端观察","","以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。"]
            for i,(ref,obs) in enumerate(zip([base]+case["probes"],recordings,strict=True)):
                data=z.read(ref["path"]) if i==0 else (OUT/row["verified_campaign"]/ref["path"]).read_bytes()
                assert digest(data)==ref["sha256"] and i==obs["input_index"]
                filename=f"input-{i}.npz"
                (folder/filename).write_bytes(data)
                inputs.append(dict(input_index=i,path=filename,sha256=ref["sha256"],stride=obs.get("stride"),
                    arguments={k:args[k] for k in ("dtypes","slots","control_values","target_control_overrides","seed") if k in args},
                    origin="冻结输入" if i==0 else ref.get("origin","受控补充输入")))
                evidence+=["",f"## {'冻结输入' if i==0 else '补充输入'} · input_index={i}","",f"[输入数组]({filename})"]
                output=cache/f"observation-{i}.npz"
                if output.exists():
                    shutil.copyfile(output,folder/output.name)
                    evidence[-1]+=f" · [双端返回值及已观察的状态]({output.name})"
                if obs.get("stride"):
                    evidence.append(f'请求步幅 {obs["stride"]}。该调用无输入张量，元素未初始化，只记录元数据。')
                evidence+=["","|对象|名称|形状|类型|值预览或属性|","|---|---|---|---|---|"]
                for key,label in [("inputs","输入"),("source","源端"),("target","目标端")]:
                    for field,val in obs[key].items():
                        if isinstance(val,dict):
                            preview=", ".join(val["preview"][:8])
                            if val["size"]>8: preview+=" …"
                            evidence.append(f'|{label}|{field}|{val["shape"]}|{val.get("native_dtype",val["dtype"])}|{preview}|')
                        else:
                            evidence.append(f"|{label}|{field}|—|—|{val}|")
            put(folder/"inputs.json",inputs)
            put(folder/"EVIDENCE.md","\n".join(evidence)+"\n")
            public_materials(root,code,row,batch,case)
            review=TEMPLATE.replace("D0001",code).replace("109组主表","468组主表")
            review=re.sub("本组材料状态：.*",f"本组材料状态：{kind}。主表对应冻结输入 0，另有 {len(recordings)-1} 条补充输入。",review)
            review=review.replace("- 与其他义务／场景存在的差异：","- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：")
            review=review.replace("现成测试来自独立公开来源，尚需核对其输入和检查目标，不把材料存在当作已保持。","公开测试和适配检查的适用性须逐项核实。源测试目标缺少证据时选择“证据不足”。")
            put(folder/"review.md",review)
            put(folder/"README.md",f"""# {code}: {source} → {target}

**唯一填写入口：[本组标注工作表](review.md)。** [返回468组总表](../../ANNOTATIONS.md)

{kind} · {row["direction"]} · [原始编号及出处](metadata.json)

## 全部材料

- [公开测试、框架参考和适配检查](../../public-tests/candidates/{code}/README.md)
- [源操作](source-operation.py) · [目标操作](target-operation.py)
- [既有登记输入](inputs.json) · [既有观察](observations.json) · [声明范围](declared-behavior-scope.json)
- [输入与双端观察对照](EVIDENCE.md) · [冻结调用参数](frozen_case.json)

## 使用说明

先核对冻结输入 0 的代码、实参、实际绑定和调用前后值，再填写工作表第二、三节及主表。补充输入的结论和证据记在第四节。程序中写出的默认参数可能受输入绑定影响，具体以 inputs.json 的 slots、dtypes 和 target_control_overrides 为准。测试意图需引用源检查及对应目标检查。
""")
            lines.append(f"|[{code}](candidates/{code}/review.md)|`{source}`|`{target}`|{kind}|待核查|待标注|待标注|—|—|")
    put(root/"candidate-index.json",index)
    put(root/"ANNOTATIONS.md","\n".join(lines)+"\n")
    put(root/"cohort.json",dict(candidates=len(index),source_cases=len({i["source_case"] for i in index}),frozen_package_sha256=digest(PACKAGE.read_bytes())))
    put(root/"README.md","""# CoSMiT · CRAFT 双向迁移标注包

从 [468 组统一标注表](ANNOTATIONS.md) 进入，每组只填写一份工作表并回填主表。每位标注者解压独立副本。建议用 VS Code 的 Markdown 预览打开链接，切换到源码编辑标签。

## 标注范围

本包包含 375 对独立程序受控配对、93 对 DLLens 或 MirrorFuzz 迁移程序，共 429 个源用例。每个程序对单独判断。编号和原始候选的映射见 [索引](candidate-index.json)。[候选范围](cohort.json)

1. 从主表点击编号，在工作表点击“全部材料”。先查双端代码、实参和输入与双端观察对照。主表和工作表第二、三节均使用冻结输入 0。写明证据文件、行号或数组坐标。
2. 判断行为时核对适用的形状、类型、返回值及调用后的外部状态。浮点数要说明容差，遇到 NaN、并列值、随机性或未初始化内存要说明可比范围。需要复核完整数组时，使用 NumPy 的 load(path, allow_pickle=False) 读取 NPZ，按 observations.json 的字段查看源端和目标端。
3. 意图判断需要从源测试的输入构造、断言或预期异常提取要检查的性质，再核对目标测试是否仍检查它。独立配对的两个操作程序来自不同源记录。公开测试和本轮受控检查只提供核查线索。缺少原断言或对应关系时可选“证据不足”，记录缺口。行为和意图分别判断。
4. 完成冻结输入标注后查补充输入，在第四节逐条填写 input_index、行为和意图、判断依据。补充输入共 871 条，其编号在每个候选内独立。注明观察到的变化和适用范围。第五节留给独立标注完成后的复核。
5. 核对总表与工作表标签一致，保存副本。完整性清单只覆盖参考材料，允许直接编辑主表和单组工作表。

## 资料说明

双端观察是本次重放的原始值摘要。受控配对使用源张量和声明类型，目标调用参数的覆盖记录见各组 inputs.json。生成程序保留了原作者或生成模型的代码注释，需根据实际调用核查。共享脚本供阅读，依赖原项目运行环境。公开测试摘录的上下文和来源见每组公开测试入口。独立审阅时先记录自己的判断。
""")
    put(root/"EXCLUSIONS.md","# 标注范围\n\n冻结包全部 468 对均在主表中。材料资格由标注者逐组核查。\n")
    return index


if __name__=="__main__":
    if DEST.exists() or DEST.with_suffix(".zip").exists():
        raise FileExistsError("Preserve existing reviewer copies")
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        root=Path(tmp)
        index=build(root)
        assert len(index)==len({r["original_id"] for r in index})==468
        assert sum(len(read(f)) for f in root.glob("candidates/*/inputs.json"))==1339
        for p in root.rglob("*.md"):
            for href in re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf-8")):
                if href.startswith("http"): continue
                target=(p.parent/href).resolve()
                assert target.is_relative_to(root) and target.exists(),(p,href)
        hashes={p.relative_to(root).as_posix():digest(p.read_bytes()) for p in root.rglob("*") if p.is_file() and p.name not in ("ANNOTATIONS.md","review.md")}
        put(root/"SHA256.json",hashes)
        shutil.copytree(root,DEST)
    shutil.make_archive(str(DEST),"zip",DEST.parent,DEST.name)
    with zipfile.ZipFile(DEST.with_suffix(".zip")) as z:
        assert z.testzip() is None
        print(len(z.namelist()),DEST.with_suffix(".zip").stat().st_size)
