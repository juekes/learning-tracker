#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析师学习监督系统 - Flask API 服务器
提供 MySQL 持久化存储的 REST API
"""

import json
import datetime
import os
from flask import Flask, request, jsonify, g, make_response
import pymysql

app = Flask(__name__)

# CORS support
@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

# ============================================================
# 数据库配置（环境变量优先）
# ============================================================
DB_CONFIG = {
    'host': os.environ.get('MYSQL_HOST', '127.0.0.1'),
    'port': int(os.environ.get('MYSQL_PORT', 3306)),
    'user': os.environ.get('MYSQL_USER', 'root'),
    'password': os.environ.get('MYSQL_PASSWORD', ''),
    'database': 'learning_tracker',
    'charset': 'utf8mb4',
    'autocommit': True,
}

def get_db():
    """获取数据库连接"""
    if 'db' not in g:
        try:
            g.db = pymysql.connect(**DB_CONFIG)
        except pymysql.Error as e:
            return None
    return g.db

@app.teardown_appcontext
def close_db(exception):
    """关闭数据库连接"""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def db_execute(sql, params=None, fetch='all'):
    """执行 SQL 并返回结果"""
    db = get_db()
    if db is None:
        return None
    try:
        with db.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql, params)
            if fetch == 'all':
                return cursor.fetchall()
            elif fetch == 'one':
                return cursor.fetchone()
            elif fetch == 'id':
                return cursor.lastrowid
            return None
    except pymysql.Error as e:
        app.logger.error(f'DB Error: {e}')
        return None

# ============================================================
# 数据库初始化
# ============================================================
def init_database():
    """检查并初始化数据库表"""
    # 先尝试连接不指定数据库来创建数据库
    try:
        conn = pymysql.connect(
            host=DB_CONFIG['host'], port=DB_CONFIG['port'],
            user=DB_CONFIG['user'], password=DB_CONFIG['password'],
            charset='utf8mb4', autocommit=True
        )
        with conn.cursor() as cursor:
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS learning_tracker "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn.close()
    except pymysql.Error as e:
        print(f'⚠️ 无法连接 MySQL，请确保 MySQL 服务已启动: {e}')
        return False

    # 创建表
    tables_sql = [
        """CREATE TABLE IF NOT EXISTS user_state (
            id INT PRIMARY KEY DEFAULT 1,
            xp INT DEFAULT 0, streak INT DEFAULT 0,
            last_study_date DATE NULL, total_pomodoros INT DEFAULT 0,
            total_hours DECIMAL(10,2) DEFAULT 0.00,
            current_mode VARCHAR(10) DEFAULT 'full',
            current_week INT DEFAULT 1, theme VARCHAR(10) DEFAULT 'dark',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            task_id VARCHAR(30) UNIQUE NOT NULL,
            done BOOLEAN DEFAULT FALSE, done_at DATE NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_task_id (task_id)
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS pomodoro_log (
            id INT AUTO_INCREMENT PRIMARY KEY,
            log_date DATE NOT NULL, count INT DEFAULT 0,
            UNIQUE KEY uk_pomo_date (log_date)
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS daily_log (
            id INT AUTO_INCREMENT PRIMARY KEY,
            log_date DATE NOT NULL, mode VARCHAR(10) DEFAULT 'full',
            pomos INT DEFAULT 0, tasks_done INT DEFAULT 0,
            hours DECIMAL(5,2) DEFAULT 0.00,
            UNIQUE KEY uk_daily_date (log_date)
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS journal_entries (
            id INT AUTO_INCREMENT PRIMARY KEY,
            entry_date DATE NOT NULL, content TEXT, tags JSON NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS achievements (
            id INT AUTO_INCREMENT PRIMARY KEY,
            achievement_key VARCHAR(50) UNIQUE NOT NULL,
            unlocked BOOLEAN DEFAULT FALSE, unlocked_at DATE NULL,
            INDEX idx_ach_key (achievement_key)
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS conflict_tags (
            id INT AUTO_INCREMENT PRIMARY KEY,
            tag_date DATE NOT NULL, tag VARCHAR(20) NOT NULL,
            UNIQUE KEY uk_conflict_date (tag_date)
        ) ENGINE=InnoDB""",
    ]

    db = get_db()
    if db is None:
        print('⚠️ 数据库连接失败')
        return False

    for sql in tables_sql:
        db_execute(sql, fetch=None)

    # 确保默认用户状态存在
    db_execute("INSERT IGNORE INTO user_state (id) VALUES (1)", fetch=None)

    print('✅ MySQL 数据库已就绪 (learning_tracker)')
    return True

# ============================================================
# API: 健康检查
# ============================================================
@app.route('/api/health', methods=['GET'])
def health():
    """健康检查"""
    db = get_db()
    db_ok = db is not None
    try:
        if db_ok:
            db.ping(reconnect=False)
    except Exception:
        db_ok = False
    return jsonify({
        'status': 'ok' if db_ok else 'degraded',
        'database': 'connected' if db_ok else 'disconnected',
        'timestamp': datetime.datetime.now().isoformat(),
    })

# ============================================================
# API: 获取全部数据
# ============================================================
@app.route('/api/data', methods=['GET'])
def get_all_data():
    """获取全部用户数据"""
    db = get_db()
    if db is None:
        return jsonify({'error': 'Database not available'}), 503

    # 用户状态
    user_state = db_execute("SELECT * FROM user_state WHERE id=1", fetch='one') or {}

    # 任务
    tasks_list = db_execute("SELECT task_id, done, done_at FROM tasks", fetch='all') or []
    tasks_dict = {}
    for t in tasks_list:
        tasks_dict[t['task_id']] = {
            'done': bool(t['done']),
            'doneAt': str(t['done_at']) if t['done_at'] else None
        }

    # 每日日志
    daily_list = db_execute("SELECT * FROM daily_log ORDER BY log_date", fetch='all') or []
    daily_dict = {}
    for d in daily_list:
        daily_dict[str(d['log_date'])] = {
            'mode': d['mode'] or 'full',
            'pomos': d['pomos'] or 0,
            'tasksDone': d['tasks_done'] or 0,
            'hours': float(d['hours'] or 0),
        }

    # 番茄记录
    pomo_list = db_execute("SELECT log_date, count FROM pomodoro_log", fetch='all') or []

    # 笔记
    journal_list = db_execute("SELECT entry_date as date, content, tags FROM journal_entries ORDER BY entry_date DESC", fetch='all') or []
    for j in journal_list:
        j['date'] = str(j['date'])
        if isinstance(j.get('tags'), str):
            j['tags'] = json.loads(j['tags'])
        elif j.get('tags') is None:
            j['tags'] = []

    # 成就
    ach_list = db_execute("SELECT achievement_key, unlocked, unlocked_at FROM achievements", fetch='all') or []
    ach_dict = {}
    for a in ach_list:
        ach_dict[a['achievement_key']] = {
            'unlocked': bool(a['unlocked']),
            'unlockedAt': str(a['unlocked_at']) if a['unlocked_at'] else None,
        }

    # 冲突标记
    conflict_list = db_execute("SELECT tag_date, tag FROM conflict_tags", fetch='all') or []
    conflict_dict = {}
    for c in conflict_list:
        conflict_dict[str(c['tag_date'])] = c['tag']

    # 计算总番茄数
    total_pomodoros = user_state.get('total_pomodoros', 0)
    if not total_pomodoros:
        total_pomodoros = sum(p['count'] or 0 for p in pomo_list)

    return jsonify({
        'xp': user_state.get('xp', 0),
        'level': 1,
        'streak': user_state.get('streak', 0),
        'lastStudyDate': str(user_state.get('last_study_date')) if user_state.get('last_study_date') else None,
        'totalPomodoros': total_pomodoros,
        'totalHours': float(user_state.get('total_hours', 0)),
        'currentMode': user_state.get('current_mode', 'full'),
        'currentWeek': user_state.get('current_week', 1),
        'theme': user_state.get('theme', 'dark'),
        'tasks': tasks_dict,
        'dailyLog': daily_dict,
        'pomoLog': pomo_list,
        'journal': journal_list,
        'achievements': ach_dict,
        'weekConflictTags': conflict_dict,
        'streakHistory': [],
    })

# ============================================================
# API: 保存全部数据
# ============================================================
@app.route('/api/data', methods=['POST'])
def save_all_data():
    """全量保存用户数据"""
    db = get_db()
    if db is None:
        return jsonify({'error': 'Database not available'}), 503

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400

    try:
        # 保存用户状态
        db_execute("""
            UPDATE user_state SET
                xp=%s, streak=%s, last_study_date=%s,
                total_pomodoros=%s, total_hours=%s,
                current_mode=%s, current_week=%s, theme=%s
            WHERE id=1
        """, (
            data.get('xp', 0),
            data.get('streak', 0),
            data.get('lastStudyDate'),
            data.get('totalPomodoros', 0),
            data.get('totalHours', 0),
            data.get('currentMode', 'full'),
            data.get('currentWeek', 1),
            data.get('theme', 'dark'),
        ), fetch=None)

        # 保存任务
        tasks = data.get('tasks', {})
        for task_id, task_data in tasks.items():
            db_execute("""
                INSERT INTO tasks (task_id, done, done_at)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE done=VALUES(done), done_at=VALUES(done_at)
            """, (task_id, task_data.get('done', False), task_data.get('doneAt')), fetch=None)

        # 保存每日日志
        daily_log = data.get('dailyLog', {})
        for date_str, log_data in daily_log.items():
            db_execute("""
                INSERT INTO daily_log (log_date, mode, pomos, tasks_done, hours)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    mode=VALUES(mode), pomos=VALUES(pomos),
                    tasks_done=VALUES(tasks_done), hours=VALUES(hours)
            """, (
                date_str,
                log_data.get('mode', 'full'),
                log_data.get('pomos', 0),
                log_data.get('tasksDone', 0),
                log_data.get('hours', 0),
            ), fetch=None)

        # 保存笔记
        journal = data.get('journal', [])
        if journal:
            # 清除旧笔记再重新插入（简单策略）
            db_execute("DELETE FROM journal_entries", fetch=None)
            for entry in journal:
                db_execute(
                    "INSERT INTO journal_entries (entry_date, content, tags) VALUES (%s, %s, %s)",
                    (entry.get('date'), entry.get('content'), json.dumps(entry.get('tags', []))),
                    fetch=None
                )

        # 保存成就
        achievements = data.get('achievements', {})
        for key, ach_data in achievements.items():
            db_execute("""
                INSERT INTO achievements (achievement_key, unlocked, unlocked_at)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE unlocked=VALUES(unlocked), unlocked_at=VALUES(unlocked_at)
            """, (key, ach_data.get('unlocked', False), ach_data.get('unlockedAt')), fetch=None)

        # 保存冲突标记
        conflict_tags = data.get('weekConflictTags', {})
        db_execute("DELETE FROM conflict_tags", fetch=None)
        for date_str, tag in conflict_tags.items():
            db_execute(
                "INSERT INTO conflict_tags (tag_date, tag) VALUES (%s, %s)",
                (date_str, tag), fetch=None
            )

        return jsonify({'status': 'ok', 'message': '数据已保存'})
    except Exception as e:
        app.logger.error(f'Save error: {e}')
        return jsonify({'error': str(e)}), 500

# ============================================================
# API: 切换任务状态
# ============================================================
@app.route('/api/task/toggle', methods=['POST'])
def toggle_task():
    """切换任务完成状态"""
    data = request.get_json(silent=True) or {}
    task_id = data.get('taskId')
    done = data.get('done', True)
    done_at = data.get('doneAt', str(datetime.date.today()))

    if not task_id:
        return jsonify({'error': 'taskId required'}), 400

    if done:
        db_execute("""
            INSERT INTO tasks (task_id, done, done_at)
            VALUES (%s, TRUE, %s)
            ON DUPLICATE KEY UPDATE done=TRUE, done_at=VALUES(done_at)
        """, (task_id, done_at), fetch=None)
    else:
        db_execute("DELETE FROM tasks WHERE task_id=%s", (task_id,), fetch=None)

    return jsonify({'status': 'ok'})

# ============================================================
# API: 记录番茄钟
# ============================================================
@app.route('/api/pomodoro', methods=['POST'])
def record_pomodoro():
    """记录一个番茄钟"""
    data = request.get_json(silent=True) or {}
    date_str = data.get('date', str(datetime.date.today()))

    db_execute("""
        INSERT INTO pomodoro_log (log_date, count) VALUES (%s, 1)
        ON DUPLICATE KEY UPDATE count = count + 1
    """, (date_str,), fetch=None)

    # 更新总番茄数
    db_execute("UPDATE user_state SET total_pomodoros = total_pomodoros + 1 WHERE id=1", fetch=None)

    # 更新每日日志
    db_execute("""
        INSERT INTO daily_log (log_date, pomos) VALUES (%s, 1)
        ON DUPLICATE KEY UPDATE pomos = pomos + 1
    """, (date_str,), fetch=None)

    return jsonify({'status': 'ok'})

# ============================================================
# API: 保存笔记
# ============================================================
@app.route('/api/journal', methods=['POST'])
def save_journal():
    """保存学习笔记"""
    data = request.get_json(silent=True) or {}
    content = data.get('content', '')
    tags = data.get('tags', [])
    date_str = data.get('date', str(datetime.date.today()))

    if not content.strip():
        return jsonify({'error': '内容不能为空'}), 400

    db_execute(
        "INSERT INTO journal_entries (entry_date, content, tags) VALUES (%s, %s, %s)",
        (date_str, content, json.dumps(tags)), fetch='id'
    )

    return jsonify({'status': 'ok', 'message': '笔记已保存'})

# ============================================================
# API: 每日签到
# ============================================================
@app.route('/api/checkin', methods=['POST'])
def daily_checkin():
    """每日签到"""
    data = request.get_json(silent=True) or {}
    date_str = data.get('date', str(datetime.date.today()))
    mode = data.get('mode', 'full')
    streak = data.get('streak', 0)

    db_execute("""
        UPDATE user_state SET last_study_date=%s, streak=%s, current_mode=%s
        WHERE id=1
    """, (date_str, streak, mode), fetch=None)

    db_execute("""
        INSERT INTO daily_log (log_date, mode) VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE mode=VALUES(mode)
    """, (date_str, mode), fetch=None)

    return jsonify({'status': 'ok'})

# ============================================================
# API: 解锁成就
# ============================================================
@app.route('/api/achievement/unlock', methods=['POST'])
def unlock_achievement():
    """解锁成就"""
    data = request.get_json(silent=True) or {}
    key = data.get('key')
    if not key:
        return jsonify({'error': 'achievement key required'}), 400

    db_execute("""
        INSERT INTO achievements (achievement_key, unlocked, unlocked_at)
        VALUES (%s, TRUE, %s)
        ON DUPLICATE KEY UPDATE unlocked=TRUE, unlocked_at=VALUES(unlocked_at)
    """, (key, str(datetime.date.today())), fetch=None)

    return jsonify({'status': 'ok'})

# ============================================================
# API: 冲突标记
# ============================================================
@app.route('/api/conflict', methods=['POST'])
def set_conflict():
    """设置冲突标记"""
    data = request.get_json(silent=True) or {}
    date_str = data.get('date', str(datetime.date.today()))
    tag = data.get('tag')  # None means clear

    if tag:
        db_execute("""
            INSERT INTO conflict_tags (tag_date, tag) VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE tag=VALUES(tag)
        """, (date_str, tag), fetch=None)
    else:
        db_execute("DELETE FROM conflict_tags WHERE tag_date=%s", (date_str,), fetch=None)

    return jsonify({'status': 'ok'})

# ============================================================
# 启动服务器
# ============================================================
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')

    print('=' * 56)
    print('  Data Analyst Learning Tracker - API Server')
    print('=' * 56)

    # 初始化数据库
    with app.app_context():
        if init_database():
            print('  API: http://127.0.0.1:5000')
            print('  Health: http://127.0.0.1:5000/api/health')
        else:
            print('  WARNING: MySQL not connected, localStorage fallback mode')
            print('  Please start MySQL service first')
    print('=' * 56)

    app.run(host='0.0.0.0', port=5000, debug=True)
