# 喵迹 PyQt6 客户端

基于 PyQt6 的“喵迹——北交大校猫状态预测仿真平台”桌面客户端工程。客户端包含登录注册、校园地图、校猫状态展示、仿真控制、轨迹回放、数据分析、个人中心、管理员后台、设置、关于、统一网络通信和 SQLite 本地缓存等模块。

## 快速开始

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python -m miaoji_client
```

## 打包 Windows exe

```bash
pyinstaller packaging/miaoji.spec
```

## 目录结构

```text
miaoji_client/
  app.py                 # QApplication 启动入口
  api/                   # 统一 HTTP API 封装
  cache/                 # SQLite 本地缓存
  models.py              # 数据模型
  services/              # 客户端业务服务
  ui/                    # PyQt6 界面模块
assets/                  # 地图、占位图片等静态资源
packaging/               # PyInstaller 打包配置
```
