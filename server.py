"""
WebSocket 回声服务器
教育项目：学习 WebSocket 协议和 Python 异步编程

这个服务器实现了最基础的 WebSocket 功能：
1. 接受客户端连接
2. 接收客户端消息
3. 将消息原样返回给客户端（回声）
4. 处理连接断开和错误

理论知识点：
- WebSocket 握手升级过程
- Python 异步编程 (async/await)
- 连接生命周期管理
- 异常处理机制
"""

import asyncio
import websockets
import logging
import time
from typing import Optional

# 配置日志记录，这对于学习 WebSocket 非常重要
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # 输出到控制台
    ]
)
logger = logging.getLogger(__name__)

# 全局计数器，用于统计连接数
connection_count = 0

async def echo_handler(websocket: websockets.WebSocketServerProtocol) -> None:
    """
    WebSocket 消息处理函数

    Args:
        websocket: WebSocket 连接对象
        # 注意：在 websockets v15.x 中，path 参数不再传递给处理器函数
        # 可以通过 websocket.request.path 获取路径

    理论要点：
    1. 这个函数是一个协程 (coroutine)
    2. 使用 async for 异步迭代接收消息
    3. 每个连接都有独立的处理函数实例
    """
    global connection_count
    connection_count += 1
    connection_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}-{connection_count}"

    logger.info(f"新连接建立: {connection_id}, 当前连接数: {connection_count}")

    try:
        # 异步迭代器模式接收消息
        # 这是 WebSocket 消息接收的标准模式
        async for message in websocket:
            logger.info(f"收到来自 {connection_id} 的消息: {repr(message)}")

            # 记录消息处理时间（用于性能学习）
            start_time = time.time()

            try:
                # 回声处理：将收到的消息原样返回
                # 在实际应用中，这里会有业务逻辑处理
                echo_message = f"Echo: {message}"
                await websocket.send(echo_message)

                # 计算响应时间
                response_time = (time.time() - start_time) * 1000
                logger.info(f"向 {connection_id} 发送回声消息，耗时: {response_time:.2f}ms")

            except websockets.exceptions.ConnectionClosed:
                # 连接已关闭，无法发送消息
                logger.warning(f"尝试向已关闭的连接 {connection_id} 发送消息")
                break

    except websockets.exceptions.ConnectionClosedOK:
        # 连接正常关闭（客户端主动关闭）
        logger.info(f"连接 {connection_id} 正常关闭")

    except websockets.exceptions.ConnectionClosedError as e:
        # 连接异常关闭（网络错误、超时等）
        logger.error(f"连接 {connection_id} 异常关闭: 代码 {e.code}, 原因 {e.reason}")

    except websockets.exceptions.PayloadTooBig:
        # 消息过大
        logger.error(f"连接 {connection_id} 发送了过大的消息")

    except Exception as e:
        # 其他未预期的错误
        logger.error(f"连接 {connection_id} 发生未知错误: {type(e).__name__}: {e}")

    finally:
        # 连接清理工作
        connection_count -= 1
        logger.info(f"连接 {connection_id} 已断开，剩余连接数: {connection_count}")


async def server_info_handler(websocket: websockets.WebSocketServerProtocol) -> None:
    """
    服务器信息处理器 - 演示路径路由

    理论要点：
    WebSocket 服务器可以根据路径提供不同的服务
    这个处理器只在 /info 路径下工作
    """
    if websocket.request.path != "/info":
        # 如果不是 /info 路径，关闭连接
        await websocket.close(1003, "不支持此路径")
        return

    logger.info(f"信息查询连接: {websocket.remote_address}")

    try:
        # 发送服务器信息
        server_info = {
            "server": "WebSocket Echo Server",
            "version": "1.0.0",
            "websocket_library": f"websockets-{websockets.__version__}",
            "python_version": "3.10.2",
            "supported_paths": ["/", "/info"],
            "message_types": ["text", "binary"],
        }

        # 将字典转换为 JSON 字符串
        import json
        info_json = json.dumps(server_info, indent=2, ensure_ascii=False)

        await websocket.send(info_json)
        logger.info(f"已向 {websocket.remote_address} 发送服务器信息")

        # 保持连接开放，允许客户端发送更多请求
        async for message in websocket:
            if message.lower() in ["info", "status", "help"]:
                await websocket.send(info_json)
            else:
                await websocket.send(f"可用命令: info, status, help")

    except websockets.exceptions.ConnectionClosed:
        logger.info(f"信息查询连接断开: {websocket.remote_address}")


async def main():
    """
    主函数：启动 WebSocket 服务器

    理论要点：
    1. 使用 websockets.serve() 创建服务器
    2. 异步上下文管理器确保资源正确释放
    3. 使用 asyncio.Future() 让服务器永远运行
    """

    # 服务器配置
    HOST = "localhost"
    PORT = 8765

    logger.info(f"正在启动 WebSocket 服务器...")
    logger.info(f"服务器地址: ws://{HOST}:{PORT}")
    logger.info(f"信息查询地址: ws://{HOST}:{PORT}/info")
    logger.info(f"使用 Python {websockets.__version__} 库")

    try:
        # 创建路由处理器 - 根据路径选择不同的处理函数
        async def router(websocket: websockets.WebSocketServerProtocol) -> None:
            """路由函数，根据请求路径分发到不同的处理器"""
            path = websocket.request.path
            logger.info(f"收到路径请求: {path}")

            if path == "/info":
                await server_info_handler(websocket)
            elif path in ["/", ""]:
                # 根路径或空路径，使用回声处理器
                await echo_handler(websocket)
            else:
                # 不支持的路径，拒绝连接
                logger.warning(f"拒绝不支持的路径: {path}")
                await websocket.close(1003, f"不支持的路径: {path}")

        # 创建 WebSocket 服务器
        async with websockets.serve(
            router,              # 路由处理器
            HOST,
            PORT,
            # 服务器配置选项
            ping_interval=20,    # 心跳间隔（秒）
            ping_timeout=90,     # 心跳超时（秒）
            close_timeout=1,     # 关闭超时（秒）
            max_size=2**20,      # 最大消息大小（1MB）
            max_queue=2**10,     # 消息队列大小（1024）
        ) as server:

            logger.info(f"✅ WebSocket 服务器启动成功！")
            logger.info(f"📡 监听地址: ws://{HOST}:{PORT}")
            logger.info(f"🔍 信息查询: ws://{HOST}:{PORT}/info")
            logger.info(f"⏹️  按 Ctrl+C 停止服务器")
            logger.info(f"🔗 连接数: {len(server.sockets)} 活跃连接")

            # 创建一个任务来定期输出服务器状态
            async def status_reporter():
                """定期报告服务器状态"""
                while True:
                    await asyncio.sleep(30)  # 每30秒报告一次
                    logger.info(f"📊 服务器状态 - 活跃连接数: {len(server.sockets)}")

            # 启动状态报告任务
            status_task = asyncio.create_task(status_reporter())

            try:
                # 让服务器永远运行
                # asyncio.Future() 创建一个永远不会完成的 Future
                await asyncio.Future()

            except asyncio.CancelledError:
                # 服务器被要求停止
                logger.info("正在关闭服务器...")
                status_task.cancel()
                try:
                    await status_task
                except asyncio.CancelledError:
                    pass

    except OSError as e:
        logger.error(f"❌ 无法启动服务器: {e}")
        logger.error(f"可能的原因：端口 {PORT} 已被占用")

    except KeyboardInterrupt:
        logger.info("\n🛑 收到中断信号，正在关闭服务器...")

    except Exception as e:
        logger.error(f"❌ 服务器运行时发生错误: {type(e).__name__}: {e}")

    finally:
        logger.info("👋 WebSocket 服务器已停止")


if __name__ == "__main__":
    """
    程序入口点

    理论要点：
    1. asyncio.run() 创建并运行事件循环
    2. 这是推荐的方式启动异步程序（Python 3.7+）
    3. 确保所有异步资源被正确清理
    """
    try:
        # 运行主函数
        asyncio.run(main())

    except KeyboardInterrupt:
        # 用户按 Ctrl+C
        print("\n👋 程序被用户中断")

    except Exception as e:
        # 其他错误
        print(f"❌ 程序运行失败: {e}")

    finally:
        print("🏁 程序结束")