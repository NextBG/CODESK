# CODESK · AI 协作创客工作台

> 人在时是工作台，人走后交给 AI。

![CODESK Hero Poster](media/CODESK_Hero_Poster.jpg)

---

## 核心思路

与其等待昂贵的通用人形机器人，不如把创客每天面对的 **2m × 1m 工作台**本身做成一台可扩展的具身智能硬件平台：

- **人在桌前**：顶部三轴龙门升顶，倒置超薄机械臂平折贴梁，前方 2 米无横梁彻底敞开，正常焊接、装车、调试零干扰。
- **人离开后**：在线多模态大模型通过顶部两台无畸变相机拍全桌，自动接管下发 3D 打印、从打印机取件放回桌面、递送/整理螺丝零件、把桌面废料直接扫进右后方垃圾桶。
- **面向未来**：底层硬件与视角标准化，未来 AI 模型越强，这张桌子能帮你干的活越多。

---

## V8.2 工程入口

- [交互预览](docs/index.html) · [总装 STEP](cad/CODESK_V8_Real_Full_Assembly.step) · [打印文件](cad/printable_3mf/)
- 建模入口为 cad/scripts/build_codesk_v8_1_all_bolts.py。保留 V7 构件库和 V8 网页导出模块。脚本生成时会覆盖同名模型和预览，请在独立副本中运行。
- 3MF 合板文件沿用 V7 名称，V8.2 已更新内容。P09、P10 是可选齿轮齿条。单独保留的旧版相机支架 STL 与 P09 齿条编号重叠，使用前核对安装接口。
- [历史材料表](BOM.md) 对应 V5，不能直接作为 V8.2 采购清单。当前结构以总装及对应脚本为准。

## 机械臂子模块

CODESK 在目录 `qdd-arm-cad` 锁定机械臂的独立 Git 版本。该子模块需要单独授权。浏览网页、下载工作台 STEP 和 3MF 时只需主仓库。要重新建模，请先安装 Git LFS 并登录有机械臂仓库权限的 GitHub 账号。

```sh
git lfs install
git clone --recurse-submodules https://github.com/NextBG/CODESK.git
cd CODESK
git -C qdd-arm-cad lfs pull
```

已有工作台副本可以在仓库根目录运行 `git submodule update --init --recursive`。脚本优先读取环境变量 `QDD_ARM_DIR` 指定的工作目录，其次读取子模块，最后兼容旧的同级机械臂目录。复现锁定版本时请清除该环境变量并初始化子模块。
