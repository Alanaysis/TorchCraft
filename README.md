# TorchCraft - PyTorch 学习平台

以关卡驱动的方式学习 PyTorch 全链路知识。

## 快速开始

### 安装

```bash
pip install -e .
```

### Docker

```bash
docker compose -f docker/docker-compose.yml up --build
```

## 使用

```bash
# 列出可用关卡
torchcraft list

# 列出所有关卡（包括未解锁的）
torchcraft list --all

# 按模块筛选
torchcraft list -m data

# 按难度筛选
torchcraft list -d beginner

# 开始一个关卡
torchcraft start data.01

# 查看关卡详情和提示
torchcraft show data.01

# 验证当前关卡代码
# (在 .torchcraft/{stage_id}/solution.py 中编写代码后)
torchcraft verify data.01

# 获取提示
torchcraft hint data.01 -l 1    # 第一层提示
torchcraft hint data.01 -l 2    # 第二层提示
torchcraft hint data.01 -l 3    # 第三层提示（参考代码）

# 查看中间状态
torchcraft observe data.01

# 查看总体进度
torchcraft progress

# 重置关卡进度
torchcraft reset data.01
```

## 关卡结构

```
stages/
├── data/           # 数据模块
│   ├── beginner/
│   ├── intermediate/
│   └── advanced/
├── model/          # 模型模块
├── training/       # 训练模块
├── evaluation/     # 评估模块
└── deploy/         # 部署模块
```

每个关卡是一个 YAML 文件，包含：
- `id`: 关卡唯一标识
- `name`: 关卡名称
- `description`: 任务描述
- `prerequisites`: 前置关卡
- `hints`: 分层提示
- `benchmark`: 验证标准
- `required_imports`: 需要的导入
- `forbidden_imports`: 禁止的导入

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black torchcraft/

# 类型检查
mypy torchcraft/
```
