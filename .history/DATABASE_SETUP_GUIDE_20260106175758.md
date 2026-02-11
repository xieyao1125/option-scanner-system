# 数据库配置指南

## 问题描述

遇到错误：
```
pymysql.err.OperationalError: (1045, "Access denied for user 'root'@'localhost' (using password: YES)")
```

## 原因

`.env` 文件中的数据库密码配置不正确。

## 解决方案

### 1. 更新 `.env` 文件

编辑 `backend/.env` 文件，修改数据库连接字符串：

```env
# 数据库配置
DATABASE_URL=mysql+pymysql://root:你的实际密码@localhost:3306/option_scanner
DB_ECHO=False
```

**注意**：将 `你的实际密码` 替换为你的 MySQL root 密码。

### 2. 创建数据库和表

执行以下命令初始化数据库：

```bash
# 创建数据库（如果不存在）
mysql -u root -p'你的密码' -e "CREATE DATABASE IF NOT EXISTS option_scanner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 执行初始化脚本
mysql -u root -p'你的密码' option_scanner < database/init.sql

# 验证表是否创建成功
mysql -u root -p'你的密码' option_scanner -e "SHOW TABLES;"
```

应该看到以下表：
- `notification_configs`
- `option_candidates`
- `option_snapshots`
- `stock_prices`
- `stocks`
- `system_configs`
- `watchlist` ✨ (新增)

### 3. 重启服务

```bash
# 停止当前服务（如果正在运行）
# 按 Ctrl+C 或使用进程管理工具

# 重新启动
./start.sh
```

## 验证

### 测试数据库连接

```bash
# 测试 MySQL 连接
mysql -u root -p'你的密码' -e "SELECT 1;"

# 查看数据库
mysql -u root -p'你的密码' -e "SHOW DATABASES;"

# 查看表结构
mysql -u root -p'你的密码' option_scanner -e "DESC watchlist;"
```

### 测试 API 接口

```bash
# 1. 测试健康检查
curl http://localhost:8000/health

# 2. 测试获取关注列表
curl http://localhost:8000/api/v1/watchlist/

# 3. 测试搜索股票
curl -X POST http://localhost:8000/api/v1/watchlist/search \
  -H "Content-Type: application/json" \
  -d '["AAPL", "TSLA"]'

# 4. 测试添加到关注列表
curl -X POST http://localhost:8000/api/v1/watchlist/ \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "name_en": "Apple Inc.", "name_cn": "苹果公司"}'
```

## 常见问题

### Q1: 忘记 MySQL root 密码怎么办？

**macOS (Homebrew):**
```bash
# 停止 MySQL
brew services stop mysql

# 以安全模式启动
mysqld_safe --skip-grant-tables &

# 连接并重置密码
mysql -u root
mysql> FLUSH PRIVILEGES;
mysql> ALTER USER 'root'@'localhost' IDENTIFIED BY '新密码';
mysql> FLUSH PRIVILEGES;
mysql> exit;

# 重启 MySQL
killall mysqld
brew services start mysql
```

### Q2: 数据库连接超时

检查 MySQL 是否正在运行：
```bash
# macOS
brew services list | grep mysql

# 启动 MySQL
brew services start mysql
```

### Q3: 表已存在错误

如果需要重新创建表：
```bash
# 删除并重新创建数据库
mysql -u root -p'你的密码' -e "DROP DATABASE IF EXISTS option_scanner;"
mysql -u root -p'你的密码' -e "CREATE DATABASE option_scanner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -u root -p'你的密码' option_scanner < database/init.sql
```

### Q4: 字符编码问题

确保数据库使用 UTF-8：
```sql
ALTER DATABASE option_scanner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 数据库表结构

### watchlist 表

```sql
CREATE TABLE watchlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE COMMENT '股票代码',
    name_en VARCHAR(100) COMMENT '英文名称',
    name_cn VARCHAR(100) COMMENT '中文名称',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='关注股票表';
```

## 安全建议

1. **不要在代码中硬编码密码**
   - 使用 `.env` 文件
   - 将 `.env` 添加到 `.gitignore`

2. **使用强密码**
   - 至少 12 个字符
   - 包含大小写字母、数字和特殊字符

3. **限制数据库访问**
   - 只允许本地连接
   - 创建专用数据库用户而不是使用 root

4. **定期备份**
   ```bash
   mysqldump -u root -p option_scanner > backup_$(date +%Y%m%d).sql
   ```

## 生产环境配置

对于生产环境，建议：

1. **创建专用数据库用户**
```sql
CREATE USER 'option_scanner'@'localhost' IDENTIFIED BY '强密码';
GRANT ALL PRIVILEGES ON option_scanner.* TO 'option_scanner'@'localhost';
FLUSH PRIVILEGES;
```

2. **更新 `.env` 配置**
```env
DATABASE_URL=mysql+pymysql://option_scanner:强密码@localhost:3306/option_scanner
```

3. **启用 SSL 连接**
```env
DATABASE_URL=mysql+pymysql://option_scanner:强密码@localhost:3306/option_scanner?ssl=true
```

## 相关文档

- [MySQL 官方文档](https://dev.mysql.com/doc/)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)
- [PyMySQL 文档](https://pymysql.readthedocs.io/)

---

**更新日期**: 2026-01-06  
**版本**: 1.0.0
