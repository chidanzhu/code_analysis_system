import sys
import os
from flask import Flask, render_template, request, jsonify
from datetime import datetime

# 先定义 MockAnalyzer 类，确保在外部可访问
class MockAnalyzer:
    def analyze_code(self, code, language="python"):
        return {
            "error_description": "AI分析器初始化失败",
            "optimization_suggestions": "请检查AI分析器配置",
            "algorithm_tags": ["unknown"],
            "difficulty_level": "beginner"
        }

print("开始导入自定义模块...")

# 初始化变量
ai_analyzer = None
db_manager = None
CodeAnalysis = None

try:
    from ai_analyzer import AIAnalyzer
    print("✅ AIAnalyzer 导入成功")
    ai_analyzer = AIAnalyzer()
except Exception as e:
    print(f"❌ AIAnalyzer 导入失败: {e}")
    # 使用预定义的模拟分析器
    ai_analyzer = MockAnalyzer()
    print("✅ 使用模拟分析器")

try:
    from database import DatabaseManager
    print("✅ DatabaseManager 导入成功")
    db_manager = DatabaseManager()
except Exception as e:
    print(f"❌ DatabaseManager 导入失败: {e}")
    db_manager = None
    print("⚠️  数据库连接失败，部分功能将不可用")

try:
    from models import CodeAnalysis
    print("✅ CodeAnalysis 导入成功")
except Exception as e:
    print(f"❌ CodeAnalysis 导入失败: {e}")
    # 简单定义 CodeAnalysis
    from dataclasses import dataclass
    from typing import List, Optional
    @dataclass
    class CodeAnalysis:
        id: Optional[int]
        code_content: str
        language: str
        error_description: Optional[str]
        optimization_suggestions: Optional[str]
        difficulty_level: str
        algorithm_tags: List[str]
        created_at: datetime
    print("✅ 使用本地定义的 CodeAnalysis")

app = Flask(__name__)

@app.route('/')
def index():
    """主页"""
    tags = []
    if db_manager:
        try:
            tags = db_manager.get_all_algorithm_tags()
        except Exception as e:
            print(f"获取标签失败: {e}")
    return render_template('index.html', algorithm_tags=tags)

@app.route('/analyze', methods=['POST'])
def analyze_code():
    """分析代码"""
    try:
        code = request.form.get('code', '')
        language = request.form.get('language', 'python')
        
        if not code.strip():
            return jsonify({'error': '代码不能为空'}), 400
        
        # 使用AI分析代码
        analysis_result = ai_analyzer.analyze_code(code, language)
        
        # 创建分析对象
        analysis = CodeAnalysis(
            id=None,
            code_content=code,
            language=language,
            error_description=analysis_result.get('error_description', ''),
            optimization_suggestions=analysis_result.get('optimization_suggestions', ''),
            difficulty_level=analysis_result.get('difficulty_level', 'beginner'),
            algorithm_tags=analysis_result.get('algorithm_tags', []),
            created_at=datetime.now()
        )
        
        # 保存到数据库
        code_id = db_manager.save_code_analysis(analysis)
        analysis.id = code_id
        
        return render_template('result.html', 
                             analysis=analysis,
                             result=analysis_result)
        
    except Exception as e:
        return jsonify({'error': f'分析失败: {str(e)}'}), 500
@app.route('/search')
def search_code():
    """搜索代码"""
    tag = request.args.get('tag', '')
    results = []
    
    if tag and db_manager:
        try:
            results = db_manager.search_by_algorithm_tag(tag)
            print(f"搜索标签 '{tag}'，找到 {len(results)} 条记录")
        except Exception as e:
            print(f"搜索失败: {e}")
    
    tags = []
    if db_manager:
        try:
            tags = db_manager.get_all_algorithm_tags()
        except Exception as e:
            print(f"获取标签失败: {e}")
    
    return render_template('search.html', 
                         results=results, 
                         algorithm_tags=tags, 
                         selected_tag=tag)

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API接口用于代码分析"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        language = data.get('language', 'python')
        
        if not code.strip():
            return jsonify({'error': '代码不能为空'}), 400
        
        analysis_result = ai_analyzer.analyze_code(code, language)
        
        return jsonify(analysis_result)
        
    except Exception as e:
        return jsonify({'error': f'分析失败: {str(e)}'}), 500

def safe_run():
    """安全运行应用"""
    try:
        print("🚀 启动代码分析教学系统...")
        print(f"📊 数据库状态: {'已连接' if db_manager else '未连接'}")
        print(f"🤖 AI分析器状态: {'真实API模式' if hasattr(ai_analyzer, 'api_key') and ai_analyzer.api_key else '模拟模式'}")
        print("🌐 访问地址: http://localhost:5000")
        print("-" * 50)
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except SystemExit as e:
        print(f"⚠️  程序被退出: {e.code}")
        if e.code == 3:
            print("💡 提示: 检测到测试脚本退出，请检查测试文件")
        return e.code
    except Exception as e:
        print(f"❌ 运行失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        print("👋 应用已停止")

if __name__ == '__main__':
    exit_code = safe_run()
    if exit_code != 0:
        print(f"程序退出，代码: {exit_code}")