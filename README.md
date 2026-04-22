# Logical Road Builder

课程小游戏：Python 3 + Pygame 2，逻辑道路搭建玩法（详见仓库内 `项目需求文档.md` / `界面需求文档.md`）。

## 环境

- Python 3.10+（推荐）
- 依赖：`pip install -r requirements.txt`

## 运行

在项目根目录执行：

```bash
python -m src.main
```

也可：`python src/main.py`（脚本内已处理路径，需在仓库根目录运行）。

## 存档路径

游玩进度（解锁、官方关最佳星等）在选关界面点击 **Save** 后写入本地 JSON（当前里程碑仅主菜单与占位页；存档结构已预留）。

- 默认文件：`save/progress.json`（相对于项目根目录）
- 该文件已加入 `.gitignore`，不会提交到 Git
- **Continue** 仅在存在**有效**存档时可用；可手动创建用于测试，例如：

```json
{
  "version": 1,
  "official": {
    "max_unlocked_level": 1,
    "best_stars": {}
  }
}
```

从关卡返回选关后须 **Save** 才落盘等行为见 `项目需求文档.md` §6.3。

## 当前进度

- 主菜单：New Game / Continue / Level Editor / Quit，新游戏确认框，Continue 与存档联动
- 选关、编辑器为占位界面，后续替换为完整实现
