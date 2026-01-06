import mysql.connector
from mysql.connector import Error
from models import CodeAnalysis, AlgorithmTag
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.database = os.getenv('DB_NAME', 'code_analysis')
        self.user = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', 'password')
        self.connection = None
        
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                auth_plugin='mysql_native_password'
            )
            return self.connection
        except Error as e:
            print(f"数据库连接错误: {e}")
            return None
    
    def save_code_analysis(self, analysis: CodeAnalysis) -> int:
        """保存代码分析结果"""
        connection = self.connect()
        if connection is None:
            return -1
            
        try:
            cursor = connection.cursor()
            
            # 插入代码分析记录
            query = """
            INSERT INTO code_analysis 
            (code_content, language, error_description, optimization_suggestions, difficulty_level)
            VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                analysis.code_content,
                analysis.language,
                analysis.error_description,
                analysis.optimization_suggestions,
                analysis.difficulty_level
            ))
            
            code_id = cursor.lastrowid
            
            # 插入算法标签关联
            for tag_name in analysis.algorithm_tags:
                # 获取标签ID
                tag_query = "SELECT id FROM algorithm_tags WHERE tag_name = %s"
                cursor.execute(tag_query, (tag_name,))
                tag_result = cursor.fetchone()
                
                if tag_result:
                    tag_id = tag_result[0]
                    mapping_query = """
                    INSERT INTO code_algorithm_mapping (code_id, tag_id, confidence_score)
                    VALUES (%s, %s, %s)
                    """
                    cursor.execute(mapping_query, (code_id, tag_id, 0.8))  # 默认置信度
            
            connection.commit()
            return code_id
            
        except Error as e:
            print(f"数据库操作错误: {e}")
            connection.rollback()
            return -1
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def search_by_algorithm_tag(self, tag_name: str) -> List[dict]:
        """根据算法标签搜索代码"""
        connection = self.connect()
        if connection is None:
            return []
            
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT ca.*, GROUP_CONCAT(at.tag_name) as tags
            FROM code_analysis ca
            JOIN code_algorithm_mapping cam ON ca.id = cam.code_id
            JOIN algorithm_tags at ON cam.tag_id = at.id
            WHERE at.tag_name = %s
            GROUP BY ca.id
            ORDER BY ca.created_at DESC
            """
            cursor.execute(query, (tag_name,))
            results = cursor.fetchall()
            return results
            
        except Error as e:
            print(f"搜索错误: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_all_algorithm_tags(self) -> List[AlgorithmTag]:
        """获取所有算法标签"""
        connection = self.connect()
        if connection is None:
            return []
            
        try:
            cursor = connection.cursor()
            query = "SELECT id, tag_name, description FROM algorithm_tags ORDER BY tag_name"
            cursor.execute(query)
            results = cursor.fetchall()
            
            tags = []
            for row in results:
                tags.append(AlgorithmTag(id=row[0], tag_name=row[1], description=row[2]))
            return tags
            
        except Error as e:
            print(f"获取标签错误: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()