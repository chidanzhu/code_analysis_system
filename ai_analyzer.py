import openai
import os
from typing import Dict, Any
import json
from dotenv import load_dotenv

load_dotenv()


class AIAnalyzer:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.base_url = "https://ai.nengyongai.cn/v1"  # 添加第三方平台地址
        
        if self.api_key:
            # 配置 OpenAI 客户端使用第三方平台
            openai.api_key = self.api_key
            openai.api_base = self.base_url  # 设置自定义 API 地址
            print(f" 使用第三方 OpenAI API: {self.base_url}")
        else:
            print("️  警告: 未找到OPENAI_API_KEY环境变量，使用模拟模式")
    
    def analyze_code(self, code: str, language: str = "python") -> Dict[str, Any]:
        """分析代码并返回结果"""
        
        # 构建提问语句
        prompt = self._build_prompt(code, language)
        
        try:
            if self.api_key:
                # 使用第三方平台的 OpenAI API
                response = openai.ChatCompletion.create(
                    model="gpt-4o-mini",  # 使用你平台支持的模型
                    messages=[
                        {"role": "system", "content": "你是一个专业的代码分析助手，能够识别代码错误、提供优化建议并分类算法。"},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=1500,
                    stream=False  # 关闭流式传输，避免复杂处理
                )
                analysis_text = response.choices[0].message.content
                print(" 使用第三方平台AI分析")
            else:
                # 如果没有API密钥，使用模拟响应
                analysis_text = self._mock_analysis(code, language)
                print(" 使用模拟分析")
            
            return self._parse_analysis_response(analysis_text)
            
        except Exception as e:
            print(f"AI分析错误: {e}")
            print("切换到模拟模式")
            # 发生错误时使用模拟分析
            analysis_text = self._mock_analysis(code, language)
            return self._parse_analysis_response(analysis_text)

    def _build_prompt(self, code: str, language: str) -> str:
        """构建提问语句"""
        return f"""请分析以下{language}代码：

```{language}
{code}
```

请按以下格式提供分析结果：

错误识别：

如果有错误，列出具体错误和位置

如果没有错误，写"无错误"

优化建议：

提供代码优化建议

包括性能、可读性、最佳实践等方面的建议

算法标签：

从以下固定标签中选择适用的算法分类（选择1-3个）：
sorting, searching, dynamic_programming, recursion, backtracking,
greedy, divide_conquer, graph_traversal, tree_operations,
string_manipulation, array_operations, linked_list, stack_queue,
hashing, bit_manipulation

难度等级：

beginner（初级）

intermediate（中级）

advanced（高级）

请严格按照以下JSON格式输出，不要包含其他内容：
{{
"error_description": "错误描述",
"optimization_suggestions": "优化建议",
"algorithm_tags": ["tag1", "tag2"],
"difficulty_level": "beginner/intermediate/advanced"
}}
"""

    def _parse_analysis_response(self, response_text: str) -> Dict[str, Any]:
        """解析AI响应"""
        try:
            # 尝试从响应中提取JSON
            lines = response_text.strip().split('\n')
            json_start = None
            json_end = None
            
            for i, line in enumerate(lines):
                if line.strip().startswith('{'):
                    json_start = i
                if line.strip().startswith('}') and json_start is not None:
                    json_end = i
                    break
            
            if json_start is not None and json_end is not None:
                json_str = '\n'.join(lines[json_start:json_end+1])
                analysis_data = json.loads(json_str)
            else:
                # 如果没有找到JSON，使用默认响应
                analysis_data = self._get_default_response()
            
            return analysis_data
            
        except json.JSONDecodeError:
            print("JSON解析错误，使用默认响应")
            return self._get_default_response()

    def _get_default_response(self) -> Dict[str, Any]:
        """获取默认响应"""
        return {
            "error_description": "无法分析代码",
            "optimization_suggestions": "请检查代码格式或重试",
            "algorithm_tags": ["unknown"],
            "difficulty_level": "beginner"
        }

    def _mock_analysis(self, code: str, language: str) -> str:
        """模拟AI响应（用于测试）"""
        # 根据代码内容提供智能模拟响应
        code_lower = code.lower()
        
        if any(word in code_lower for word in ['sort', 'bubble', 'quick', 'merge']):
            tags = ['sorting', 'array_operations']
            difficulty = 'intermediate'
            suggestions = "1. 考虑使用更高效的排序算法\\n2. 添加输入验证\\n3. 优化空间复杂度"
        elif any(word in code_lower for word in ['search', 'find', 'binary']):
            tags = ['searching', 'array_operations']
            difficulty = 'intermediate' 
            suggestions = "1. 确保输入数据已排序\\n2. 考虑边界条件\\n3. 优化时间复杂度"
        elif any(word in code_lower for word in ['fibonacci', 'factorial', 'recursive']):
            tags = ['recursion', 'dynamic_programming']
            difficulty = 'intermediate'
            suggestions = "1. 添加递归终止条件检查\\n2. 考虑使用记忆化优化\\n3. 注意栈溢出风险"
        elif any(word in code_lower for word in ['tree', 'node', 'binary']):
            tags = ['tree_operations', 'recursion']
            difficulty = 'advanced'
            suggestions = "1. 实现树遍历方法\\n2. 添加节点删除功能\\n3. 平衡树结构"
        else:
            tags = ['unknown']
            difficulty = 'beginner'
            suggestions = "1. 添加类型注解\\n2. 使用更描述性的变量名\\n3. 添加错误处理"
        
        return f'''\n{{
"error_description": "无错误",
"optimization_suggestions": "{suggestions}",
"algorithm_tags": {tags},
"difficulty_level": "{difficulty}"
}}\n'''
