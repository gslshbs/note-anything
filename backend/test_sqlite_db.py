#!/usr/bin/env python3
"""
SQLite Database Functionality Test Script
Used to verify various functions of the new SQLite database manager
"""

import os
import sys
import tempfile
import logging
from database_sqlite import SQLiteDatabaseManager

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_knowledge_base_operations():
    """测试知识库操作"""
    print("🧪 测试知识库操作...")
    
    # 使用临时文件进行测试
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = SQLiteDatabaseManager(db_path)
        
        # 测试创建知识库
        assert db.create_knowledge_base("test_kb_1", "测试知识库1", "这是第一个测试知识库"), "创建知识库失败"
        assert db.create_knowledge_base("test_kb_2", "测试知识库2"), "创建知识库失败"
        
        # 测试重复创建（应该失败）
        assert not db.create_knowledge_base("test_kb_1", "重复知识库"), "重复创建应该失败"
        
        # 测试列出知识库
        kb_list = db.list_knowledge_bases()
        assert len(kb_list) == 2, f"应该有2个知识库，实际有{len(kb_list)}个"
        # 检查两个知识库都存在（不依赖特定顺序，因为创建时间可能相同）
        kb_names = [kb["name"] for kb in kb_list]
        assert "测试知识库1" in kb_names, "缺少测试知识库1"
        assert "测试知识库2" in kb_names, "缺少测试知识库2"
        
        # 测试删除知识库
        assert db.delete_knowledge_base("test_kb_2"), "删除知识库失败"
        kb_list = db.list_knowledge_bases()
        assert len(kb_list) == 1, f"删除后应该有1个知识库，实际有{len(kb_list)}个"
        
        print("✅ 知识库操作测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 知识库操作测试失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists(db_path):
            os.unlink(db_path)

def test_knowledge_entry_operations():
    """测试知识条目操作"""
    print("🧪 测试知识条目操作...")
    
    # 使用临时文件进行测试
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = SQLiteDatabaseManager(db_path)
        
        # 创建测试知识库
        db.create_knowledge_base("test_kb", "测试知识库", "用于测试条目操作")
        db.switch_knowledge_base("test_kb")
        
        # 测试添加知识条目
        assert db.add_knowledge_entry(
            entry_id="entry_1",
            content="这是第一个测试条目，包含一些测试内容。",
            location="北京市海淀区",
            coordinates="39.9042,116.4074",
            image_paths=["test1.jpg", "test2.png"],
            video_paths=["test.mp4"]
        ), "添加知识条目失败"
        
        assert db.add_knowledge_entry(
            entry_id="entry_2",
            content="这是第二个测试条目，用于搜索测试。",
            location="上海市浦东新区"
        ), "添加知识条目失败"
        
        # 测试重复添加（应该失败）
        assert not db.add_knowledge_entry("entry_1", "重复条目"), "重复添加应该失败"
        
        # 测试获取单个条目
        entry = db.get_entry_by_id("entry_1")
        assert entry is not None, "获取条目失败"
        assert entry["content"] == "这是第一个测试条目，包含一些测试内容。", "条目内容不匹配"
        assert entry["location"] == "北京市海淀区", "条目位置不匹配"
        assert len(entry["image_paths"]) == 2, "图片路径数量不匹配"
        
        # 测试列出条目
        entries = db.list_knowledge_entries()
        assert len(entries) == 2, f"应该有2个条目，实际有{len(entries)}个"
        
        # 测试获取引用
        references = db.get_references(["entry_1", "entry_2"])
        assert len(references) == 2, f"应该获取到2个引用，实际有{len(references)}个"
        
        # 测试更新条目
        assert db.update_knowledge_entry(
            "entry_1",
            "更新后的内容",
            location="深圳市南山区"
        ), "更新条目失败"
        
        updated_entry = db.get_entry_by_id("entry_1")
        assert updated_entry["content"] == "更新后的内容", "更新内容不匹配"
        assert updated_entry["location"] == "深圳市南山区", "更新位置不匹配"
        
        # 测试删除条目
        assert db.delete_knowledge_entry("entry_2"), "删除条目失败"
        entries = db.list_knowledge_entries()
        assert len(entries) == 1, f"删除后应该有1个条目，实际有{len(entries)}个"
        
        print("✅ 知识条目操作测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 知识条目操作测试失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists(db_path):
            os.unlink(db_path)

def test_full_text_search():
    """测试全文搜索功能"""
    print("🧪 测试全文搜索功能...")
    
    # 使用临时文件进行测试
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = SQLiteDatabaseManager(db_path)
        
        # 创建测试知识库
        db.create_knowledge_base("search_test", "搜索测试知识库")
        db.switch_knowledge_base("search_test")
        
        # 添加测试数据
        test_entries = [
            {
                "id": "python_1",
                "content": "Python是一种高级编程语言，广泛用于数据科学和机器学习。",
                "location": "技术文档"
            },
            {
                "id": "sqlite_1", 
                "content": "SQLite是一个轻量级的关系数据库管理系统，支持SQL查询。",
                "location": "数据库文档"
            },
            {
                "id": "search_1",
                "content": "全文搜索功能可以帮助用户快速找到相关内容。",
                "location": "功能说明"
            },
            {
                "id": "ai_1",
                "content": "人工智能和机器学习正在改变我们的世界。",
                "location": "AI研究"
            }
        ]
        
        for entry in test_entries:
            db.add_knowledge_entry(
                entry_id=entry["id"],
                content=entry["content"],
                location=entry["location"]
            )
        
        # 测试搜索
        results = db.search_entries("Python")
        assert len(results) >= 1, "搜索Python应该有结果"
        assert any("Python" in r["content"] for r in results), "搜索结果应该包含Python"
        
        results = db.search_entries("数据库")
        assert len(results) >= 1, "搜索数据库应该有结果"
        
        results = db.search_entries("机器学习")
        assert len(results) >= 2, "搜索机器学习应该有多个结果"
        
        results = db.search_entries("不存在的内容xyz123")
        assert len(results) == 0, "搜索不存在的内容应该没有结果"
        
        print("✅ 全文搜索功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 全文搜索功能测试失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists(db_path):
            os.unlink(db_path)

def test_database_stats():
    """测试数据库统计功能"""
    print("🧪 测试数据库统计功能...")
    
    # 使用临时文件进行测试
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = SQLiteDatabaseManager(db_path)
        
        # 初始统计
        stats = db.get_stats()
        assert stats["knowledge_bases"] == 0, "初始知识库数量应该为0"
        assert stats["total_entries"] == 0, "初始条目数量应该为0"
        
        # 添加数据
        db.create_knowledge_base("stats_test", "统计测试")
        db.switch_knowledge_base("stats_test")
        
        for i in range(5):
            db.add_knowledge_entry(f"entry_{i}", f"测试条目{i}")
        
        # 检查统计
        stats = db.get_stats()
        assert stats["knowledge_bases"] == 1, "应该有1个知识库"
        assert stats["total_entries"] == 5, "应该有5个条目"
        assert stats["current_kb_entries"] == 5, "当前知识库应该有5个条目"
        assert stats["current_kb_id"] == "stats_test", "当前知识库ID不匹配"
        
        print("✅ 数据库统计功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 数据库统计功能测试失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists(db_path):
            os.unlink(db_path)

def test_error_handling():
    """测试错误处理"""
    print("🧪 测试错误处理...")
    
    # 使用临时文件进行测试
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = SQLiteDatabaseManager(db_path)
        
        # 测试在没有选择知识库的情况下添加条目
        try:
            db.add_knowledge_entry("test", "内容")
            assert False, "应该抛出异常"
        except Exception:
            pass  # 预期的异常
        
        # 测试获取不存在的条目
        entry = db.get_entry_by_id("not_exist")
        assert entry is None, "不存在的条目应该返回None"
        
        # 测试删除不存在的知识库
        result = db.delete_knowledge_base("not_exist")
        assert not result, "删除不存在的知识库应该返回False"
        
        # 测试更新不存在的条目
        result = db.update_knowledge_entry("not_exist", "新内容")
        assert not result, "更新不存在的条目应该返回False"
        
        print("✅ 错误处理测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 错误处理测试失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists(db_path):
            os.unlink(db_path)

def main():
    """运行所有测试"""
    print("🚀 开始SQLite数据库功能测试")
    print("=" * 50)
    
    tests = [
        test_knowledge_base_operations,
        test_knowledge_entry_operations,
        test_full_text_search,
        test_database_stats,
        test_error_handling
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ 测试 {test_func.__name__} 出现异常: {e}")
            failed += 1
        print()
    
    print("=" * 50)
    print(f"📊 测试结果: {passed} 通过, {failed} 失败")
    
    if failed == 0:
        print("🎉 所有测试通过！SQLite数据库功能正常。")
        return True
    else:
        print("⚠️  部分测试失败，请检查代码。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)