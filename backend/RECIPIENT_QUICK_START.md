# 收件人管理系统快速开始指南

## 10分钟快速上手

### 1. 数据库迁移 (2分钟)

```bash
cd /mnt/d/work_other_idea/cursor/self_service/backend

# 生成迁移脚本
alembic revision --autogenerate -m "Add recipient management tables"

# 执行迁移
alembic upgrade head

# 验证表已创建
psql -h localhost -p 5433 -U ards_user -d ards_db -c "\dt email_*"
```

预期输出:
```
                      List of relations
 Schema |            Name            | Type  |   Owner
--------+----------------------------+-------+-----------
 public | email_recipient_groups     | table | ards_user
 public | email_recipients           | table | ards_user
 public | recipient_group_members    | table | ards_user
```

### 2. 启动服务 (1分钟)

```bash
# 如果服务已运行，重启以加载新代码
cd /mnt/d/work_other_idea/cursor/self_service
docker-compose restart backend

# 查看日志确认启动成功
docker-compose logs -f backend
```

### 3. 测试 API (7分钟)

#### 获取认证 Token
```bash
# 登录获取 token
curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "your_password"}'

# 保存返回的 token
export TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

#### 测试收件人 API

**创建收件人**:
```bash
curl -X POST http://localhost:8001/api/v1/recipients \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "张三",
    "email": "zhangsan@example.com",
    "department": "IT部门"
  }'
```

**查询收件人**:
```bash
curl -X GET http://localhost:8001/api/v1/recipients \
  -H "Authorization: Bearer $TOKEN"
```

**更新收件人**:
```bash
curl -X PUT http://localhost:8001/api/v1/recipients/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "department": "工程部门"
  }'
```

#### 测试收件人组 API

**创建收件人组**:
```bash
curl -X POST http://localhost:8001/api/v1/recipient-groups \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "IT团队",
    "description": "IT部门全体成员",
    "recipient_ids": [1]
  }'
```

**添加组成员**:
```bash
curl -X POST http://localhost:8001/api/v1/recipient-groups/1/members \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_ids": [2, 3]
  }'
```

**查询收件人组（含成员）**:
```bash
curl -X GET http://localhost:8001/api/v1/recipient-groups/1 \
  -H "Authorization: Bearer $TOKEN"
```

## 常用操作示例

### 批量创建收件人

```bash
#!/bin/bash
TOKEN="your_token_here"

# 创建多个收件人
declare -a recipients=(
  '{"name":"张三","email":"zhangsan@example.com","department":"IT"}'
  '{"name":"李四","email":"lisi@example.com","department":"HR"}'
  '{"name":"王五","email":"wangwu@example.com","department":"Finance"}'
)

for recipient in "${recipients[@]}"; do
  curl -X POST http://localhost:8001/api/v1/recipients \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d "$recipient"
  sleep 0.5
done
```

### 按部门查询收件人

```bash
# 查询 IT 部门的收件人
curl -X GET "http://localhost:8001/api/v1/recipients?department=IT&status=active" \
  -H "Authorization: Bearer $TOKEN"
```

### 搜索收件人

```bash
# 搜索姓名或邮箱包含"张"的收件人
curl -X GET "http://localhost:8001/api/v1/recipients?search=张" \
  -H "Authorization: Bearer $TOKEN"
```

### 获取所有部门列表

```bash
curl -X GET http://localhost:8001/api/v1/recipients/departments/list \
  -H "Authorization: Bearer $TOKEN"
```

## 在任务中使用收件人组

### 更新任务邮件配置

```bash
curl -X PUT http://localhost:8001/api/v1/tasks/1/email-config \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "subject_template": "每日报表 - {date}",
    "body_template": "请查收附件中的报表",
    "recipient_group_id": 1,
    "cc_group_id": 2,
    "recipients": "extra@example.com",
    "send_on_success": true,
    "send_on_failure": true,
    "is_enabled": true
  }'
```

## API 文档访问

浏览器打开:
```
http://localhost:8001/docs
```

找到以下 API 组:
- **Email Recipients** - 收件人管理
- **Email Recipient Groups** - 收件人组管理

## 常见问题

### Q1: 创建收件人时提示"Email address already exists"
**A**: 邮箱地址必须唯一。先搜索是否已存在该邮箱，如果存在则更新而非创建。

```bash
# 搜索邮箱
curl -X GET "http://localhost:8001/api/v1/recipients?search=zhangsan@example.com" \
  -H "Authorization: Bearer $TOKEN"
```

### Q2: 添加组成员时提示"One or more recipient IDs are invalid"
**A**: 确保收件人 ID 存在。先创建收件人，再添加到组。

```bash
# 先获取收件人列表，确认 ID
curl -X GET http://localhost:8001/api/v1/recipients \
  -H "Authorization: Bearer $TOKEN"
```

### Q3: 如何停用收件人而不删除？
**A**: 使用 PUT 更新 `is_active` 字段为 `false`。

```bash
curl -X PUT http://localhost:8001/api/v1/recipients/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "is_active": false
  }'
```

### Q4: 删除收件人后会影响已有任务吗？
**A**: 如果收件人在任务的收件人组中，删除后该组的成员会减少。建议先停用而非删除。

### Q5: 如何批量移除组成员？
**A**: 使用 DELETE 请求并提供成员 ID 列表。

```bash
curl -X DELETE http://localhost:8001/api/v1/recipient-groups/1/members \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_ids": [2, 3]
  }'
```

## 数据验证规则

### 收件人
- **姓名**: 必填，1-100 字符
- **邮箱**: 必填，有效邮箱格式，唯一，最长 255 字符
- **部门**: 可选，最长 100 字符
- **状态**: 布尔值，默认 true

### 收件人组
- **组名**: 必填，1-100 字符，唯一
- **描述**: 可选，文本
- **状态**: 布尔值，默认 true
- **成员**: 可选，有效收件人 ID 数组

## Python 客户端示例

```python
import httpx
import asyncio

class RecipientClient:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.headers = {"Authorization": f"Bearer {token}"}

    async def create_recipient(self, name: str, email: str, department: str = None):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/recipients",
                headers=self.headers,
                json={
                    "name": name,
                    "email": email,
                    "department": department,
                    "is_active": True
                }
            )
            response.raise_for_status()
            return response.json()

    async def create_group(self, name: str, description: str, recipient_ids: list):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/recipient-groups",
                headers=self.headers,
                json={
                    "name": name,
                    "description": description,
                    "recipient_ids": recipient_ids,
                    "is_active": True
                }
            )
            response.raise_for_status()
            return response.json()

    async def list_recipients(self, **filters):
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/recipients",
                headers=self.headers,
                params=filters
            )
            response.raise_for_status()
            return response.json()

# 使用示例
async def main():
    client = RecipientClient("http://localhost:8001", "your_token_here")

    # 创建收件人
    recipient = await client.create_recipient(
        name="测试用户",
        email="test@example.com",
        department="测试部门"
    )
    print(f"Created recipient: {recipient['id']}")

    # 创建收件人组
    group = await client.create_group(
        name="测试组",
        description="测试用途",
        recipient_ids=[recipient['id']]
    )
    print(f"Created group: {group['id']}")

    # 查询收件人
    recipients = await client.list_recipients(status="active", department="测试部门")
    print(f"Found {recipients['total']} recipients")

if __name__ == "__main__":
    asyncio.run(main())
```

## JavaScript 客户端示例

```javascript
class RecipientClient {
  constructor(baseUrl, token) {
    this.baseUrl = baseUrl;
    this.headers = {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    };
  }

  async createRecipient(name, email, department = null) {
    const response = await fetch(`${this.baseUrl}/api/v1/recipients`, {
      method: 'POST',
      headers: this.headers,
      body: JSON.stringify({
        name,
        email,
        department,
        is_active: true
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${await response.text()}`);
    }

    return response.json();
  }

  async createGroup(name, description, recipientIds) {
    const response = await fetch(`${this.baseUrl}/api/v1/recipient-groups`, {
      method: 'POST',
      headers: this.headers,
      body: JSON.stringify({
        name,
        description,
        recipient_ids: recipientIds,
        is_active: true
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${await response.text()}`);
    }

    return response.json();
  }

  async listRecipients(filters = {}) {
    const params = new URLSearchParams(filters);
    const response = await fetch(
      `${this.baseUrl}/api/v1/recipients?${params}`,
      { headers: this.headers }
    );

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${await response.text()}`);
    }

    return response.json();
  }
}

// 使用示例
const client = new RecipientClient('http://localhost:8001', 'your_token_here');

// 创建收件人
const recipient = await client.createRecipient(
  '测试用户',
  'test@example.com',
  '测试部门'
);
console.log('Created recipient:', recipient.id);

// 创建收件人组
const group = await client.createGroup(
  '测试组',
  '测试用途',
  [recipient.id]
);
console.log('Created group:', group.id);

// 查询收件人
const recipients = await client.listRecipients({
  status: 'active',
  department: '测试部门'
});
console.log('Found', recipients.total, 'recipients');
```

## 下一步

1. **前端实现**: 参考 `RECIPIENT_SYSTEM_SUMMARY.md` 中的前端实现指南
2. **邮件集成**: 修改邮件发送器以支持收件人组解析
3. **测试**: 编写单元测试和集成测试
4. **文档**: 更新用户手册

## 更多信息

- 完整 API 文档: `RECIPIENT_MANAGEMENT.md`
- 实现总结: `RECIPIENT_SYSTEM_SUMMARY.md`
- 变更日志: `../log.md`
- API 交互式文档: http://localhost:8001/docs
