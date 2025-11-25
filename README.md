# WebSocket 学习项目

## 项目概述
这是一个专注于学习 WebSocket 协议和 Python 异步编程的教育项目。我们将从最基础的概念开始，逐步构建一个完整的 WebSocket 服务器。

## 环境要求
- Python 3.10.2
- websockets 库 v15.0.1
- 虚拟环境已配置完成

## 学习路径（理论优先）

### 第一部分：WebSocket 协议基础

#### 什么是 WebSocket？
WebSocket 是一种在单个 TCP 连接上进行全双工通信的协议。它于 2011 年被 IETF 标准化为 RFC 6455。

#### WebSocket vs HTTP 对比

**HTTP 协议特点：**
- 请求-响应模式
- 无状态
- 单向通信
- 每次请求都需要建立新连接

**WebSocket 协议特点：**
- 全双工通信（双向同时）
- 持久连接
- 有状态
- 低延迟数据传输

#### WebSocket 握手过程

1. **客户端发起 HTTP 请求**：
```http
GET /chat HTTP/1.1
Host: localhost:8765
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: x3JJHMbDL1EzLkh9GBhXDw==
Sec-WebSocket-Protocol: chat, superchat
Sec-WebSocket-Version: 13
Origin: http://localhost:8765
```

2. **服务器响应**：
```http
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: HSmrc0sMlYUkAGmm5OPpG2HaGWk=
```

3. **连接建立**：从 HTTP 升级为 WebSocket 协议

#### WebSocket 帧结构
WebSocket 数据以帧的形式传输，每个帧包含：
- FIN 位：标识是否为消息的最后一个帧
- 操作码：定义帧类型（文本、二进制、控制帧等）
- 掩码：客户端发送的数据必须掩码
- 负载数据：实际传输的内容

### 第二部分：Python 异步编程基础

#### 为什么需要异步编程？
传统的同步 I/O 模型中，一个连接阻塞会影响其他连接。异步编程允许在等待 I/O 操作时执行其他任务。

#### asyncio 事件循环
```python
import asyncio

async def main():
    print("开始")
    await asyncio.sleep(1)  # 非阻塞等待
    print("结束")

# 事件循环运行
asyncio.run(main())
```

#### async/await 关键字
- `async def`：定义协程函数
- `await`：暂停协程，等待异步操作完成
- 协程可以被调度和暂停，但不阻塞整个程序

#### 异步上下文管理器
```python
async with websockets.serve(handler, "localhost", 8765):
    # 服务器运行的上下文
    await asyncio.Future()  # 永远运行
```

### 第三部分：websockets 库架构

#### 核心组件
1. **WebSocketServerProtocol**：服务器端 WebSocket 连接
2. **WebSocketClientProtocol**：客户端 WebSocket 连接
3. **serve() 函数**：创建 WebSocket 服务器

#### 消息处理模式
```python
async def handler(websocket):
    # 异步迭代器模式
    async for message in websocket:
        await websocket.send(f"Echo: {message}")
```

#### 连接生命周期
1. **建立连接**：HTTP 握手升级
2. **消息交换**：双向数据传输
3. **保持连接**：心跳检测
4. **关闭连接**：优雅关闭或异常断开

### 第四部分：错误处理机制

#### 常见异常类型
- `ConnectionClosed`：连接被关闭
- `ConnectionClosedError`：连接错误关闭
- `ConnectionClosedOK`：连接正常关闭
- `PayloadTooBig`：消息过大
- `InvalidHandshake`：握手失败

#### 错误处理策略
```python
try:
    async for message in websocket:
        await websocket.send(process_message(message))
except websockets.exceptions.ConnectionClosed:
    print("客户端断开连接")
except Exception as e:
    print(f"未知错误: {e}")
```

### 第五部分：实践应用

#### 回声服务器原理
回声服务器是最简单的 WebSocket 应用：
1. 接收客户端消息
2. 将消息原样返回给客户端
3. 保持连接直到客户端断开

## 实践步骤

### 步骤1：运行基础服务器
```bash
# 激活虚拟环境
source .venv/Scripts/activate

# 启动服务器
python server.py
```

### 步骤2：使用客户端测试
打开 `simple_client.html` 在浏览器中，连接到 `ws://localhost:8765`

### 步骤3：观察和理解
- 观察连接建立过程
- 测试消息发送和接收
- 观察连接关闭行为

## 关键学习要点

### 理论理解
✅ WebSocket 协议的工作原理
✅ HTTP 到 WebSocket 的升级过程
✅ 异步编程的核心概念
✅ 事件循环和协程机制

### 实践技能
✅ 使用 websockets 库创建服务器
✅ 处理 WebSocket 连接生命周期
✅ 实现消息的发送和接收
✅ 基本的错误处理和异常管理

### 调试技巧
✅ 使用浏览器开发者工具观察 WebSocket 连接
✅ 查看网络面板中的 WebSocket 帧
✅ 理解连接状态码和错误信息

## 扩展学习

在掌握基础后，可以学习：
- 多客户端连接管理
- 消息广播机制
- 认证和授权
- 消息持久化
- 性能优化

## 常见问题解答

**Q: 为什么选择 WebSocket 而不是 HTTP 轮询？**
A: WebSocket 提供更低的延迟和更少的网络开销，特别适合实时应用。

**Q: 异步编程比同步编程复杂，为什么还要学习？**
A: WebSocket 本质上是异步的，异步编程能更好地处理并发连接，提高服务器性能。

**Q: 如何调试 WebSocket 连接问题？**
A: 使用浏览器开发者工具的 Network 面板，查看 WebSocket 连接的详细信息和帧数据。

**Q: 什么时候应该使用 WebSocket？**
A: 实时聊天、在线游戏、股票行情、协作编辑等需要低延迟双向通信的场景。