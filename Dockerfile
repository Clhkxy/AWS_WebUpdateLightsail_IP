# 使用轻量级的 Python 镜像
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 防止 Python 产生 pyc 文件，并将输出直接打印到控制台
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# 安装依赖
# 先复制 requirements.txt 以利用 Docker 缓存层
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目代码
COPY . .

# 暴露 Flask 运行的端口
EXPOSE 5000

# 启动命令
CMD ["python", "app.py"]
