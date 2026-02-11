"""
策略执行引擎 - 安全沙箱执行
"""
import re
import math
from typing import Dict, Any, Tuple
from app.core.logger import logger


class StrategyExecutor:
    """策略执行器 - 使用安全的沙箱环境"""

    # 允许的内置函数白名单
    ALLOWED_BUILTINS = {
        'abs': abs,
        'min': min,
        'max': max,
        'round': round,
        'int': int,
        'float': float,
        'str': str,
        'bool': bool,
        'len': len,
        'range': range,
        'sum': sum,
        'Math': math,  # 数学函数
    }

    # 危险关键字黑名单（使用函数调用模式匹配，避免误判变量名）
    DANGEROUS_PATTERNS = [
        r'\bimport\s+',
        r'\beval\s*\(',
        r'\bexec\s*\(',
        r'\bcompile\s*\(',
        r'__import__\s*\(',
        r'\bopen\s*\(',  # 匹配 open( 而不是变量 open
        r'\bfile\s*\(',
        r'\binput\s*\(',
        r'raw_input\s*\(',
        r'\breload\s*\(',
        r'execfile\s*\(',
        r'\bglobals\s*\(',
        r'\blocals\s*\(',
        r'\bvars\s*\(',
        r'\bdir\s*\(',
        r'\bgetattr\s*\(',
        r'\bsetattr\s*\(',
        r'\bdelattr\s*\(',
        r'\bhasattr\s*\(',
        r'__\w+__',  # 双下划线方法
        r'\bos\.',
        r'\bsys\.',
        r'\bsubprocess\.',
    ]

    @classmethod
    def validate_code(cls, code: str) -> Tuple[bool, str]:
        """
        验证代码安全性
        
        Args:
            code: 策略代码
            
        Returns:
            (是否安全, 错误信息)
        """
        # 检查危险模式（使用正则表达式精确匹配函数调用）
        for pattern in cls.DANGEROUS_PATTERNS:
            match = re.search(pattern, code)
            if match:
                return False, f"代码包含危险操作: {match.group()}"
        
        # 检查是否包含必要的返回值
        if 'signal' not in code:
            return False, "策略代码必须设置 signal 变量"
        
        if 'msg' not in code:
            return False, "策略代码必须设置 msg 变量"
        
        return True, ""

    @classmethod
    def execute(cls, code: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        在安全沙箱中执行策略代码
        
        Args:
            code: 策略代码
            context: 执行上下文（股票数据）
            
        Returns:
            执行结果 {signal, msg, success, error}
        """
        try:
            # 1. 验证代码安全性
            is_safe, error_msg = cls.validate_code(code)
            if not is_safe:
                logger.warning(f"策略代码不安全: {error_msg}")
                return {
                    "signal": "HOLD",
                    "msg": "策略执行失败",
                    "success": False,
                    "error": error_msg
                }

            # 2. 准备执行环境
            # 创建受限的全局命名空间
            safe_globals = {
                '__builtins__': cls.ALLOWED_BUILTINS,
                'Math': math,
            }
            
            # 创建本地命名空间，注入上下文变量
            safe_locals = {**context}
            
            # 3. 转换 JavaScript 风格代码为 Python
            python_code = cls._convert_js_to_python(code)
            
            # 4. 执行代码
            exec(python_code, safe_globals, safe_locals)
            
            # 5. 提取结果
            signal = safe_locals.get('signal', 'HOLD')
            msg = safe_locals.get('msg', '无信号')
            
            # 6. 验证信号值
            if signal not in ['BUY', 'SELL', 'HOLD']:
                logger.warning(f"无效的信号值: {signal}")
                return {
                    "signal": "HOLD",
                    "msg": "策略返回了无效的信号",
                    "success": False,
                    "error": f"signal 必须是 BUY/SELL/HOLD，当前值: {signal}"
                }
            
            logger.info(f"策略执行成功: signal={signal}, msg={msg}")
            return {
                "signal": signal,
                "msg": str(msg),
                "success": True,
                "error": None
            }
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"策略执行异常: {error_msg}")
            return {
                "signal": "HOLD",
                "msg": "策略执行出错",
                "success": False,
                "error": error_msg
            }

    @staticmethod
    def _convert_js_to_python(code: str) -> str:
        """
        将 JavaScript 风格代码转换为 Python
        
        Args:
            code: JavaScript 风格代码
            
        Returns:
            Python 代码
        """
        # 第一步：转换模板字符串（必须在其他转换之前）
        def replace_template_string(match):
            content = match.group(1)
            # 在模板字符串内部进行转换
            # 1. 转换 Math.abs(x).toFixed(n) -> round(abs(x), n)
            content = re.sub(r'Math\.abs\(([^)]+)\)\.toFixed\((\d+)\)', r'round(abs(\1), \2)', content)
            # 2. 转换剩余的 Math.abs()
            content = re.sub(r'Math\.abs\(([^)]+)\)', r'abs(\1)', content)
            # 3. 转换剩余的 .toFixed() - 支持变量名
            content = re.sub(r'(\w+)\.toFixed\((\d+)\)', r'round(\1, \2)', content)
            # 4. 将 ${...} 转换为 {...}
            content = re.sub(r'\$\{([^}]+)\}', r'{\1}', content)
            return f'f"{content}"'
        
        code = re.sub(r'`([^`]*)`', replace_template_string, code)
        
        # 第二步：逐行处理其他转换
        lines = code.split('\n')
        result_lines = []
        
        for line in lines:
            # 转换注释
            line = re.sub(r'//(.*?)$', r'#\1', line)
            
            # 移除 const/let/var 声明
            line = re.sub(r'^\s*(const|let|var)\s+', '', line)
            
            # 转换 Math 方法
            line = re.sub(r'Math\.abs\(', 'abs(', line)
            line = re.sub(r'Math\.floor\(', 'int(', line)
            line = re.sub(r'Math\.ceil\(', 'math.ceil(', line)
            line = re.sub(r'Math\.round\(', 'round(', line)
            
            # 转换普通的 .toFixed(n) 为 round(x, n)
            line = re.sub(r'(\w+)\.toFixed\((\d+)\)', r'round(\1, \2)', line)
            
            # 转换 && 为 and
            line = line.replace('&&', ' and ')
            
            # 转换 || 为 or
            line = line.replace('||', ' or ')
            
            # 转换 === 为 ==
            line = line.replace('===', '==')
            
            # 转换 !== 为 !=
            line = line.replace('!==', '!=')
            
            # 移除分号
            line = line.replace(';', '')
            
            # 转换 else if 为 elif（必须在移除 } 之前）
            line = line.replace('else if', 'elif')
            
            # 转换 if/elif/else 后的 { 为 :
            line = re.sub(r'\)\s*\{', '):', line)
            line = re.sub(r'else\s*\{', 'else:', line)
            
            # 移除代码块结束的 }
            # 策略：移除 } 后面跟着 elif/else 的情况，以及单独的 }
            line = re.sub(r'\}\s+(elif|else)', r'\1', line)  # } elif -> elif
            line = re.sub(r'^\s*\}\s*$', '', line)  # 单独一行的 }
            line = re.sub(r'\}\s*$', '', line)  # 行尾的 }
            
            # 移除前导和尾随空白，但保留缩进
            stripped = line.strip()
            if not stripped:
                continue
            
            # 重新添加正确的缩进
            # 计算原始缩进
            indent_match = re.match(r'^(\s*)', line)
            indent = indent_match.group(1) if indent_match else ''
            
            # 如果是 elif 或 else，移除多余的空格
            if stripped.startswith(('elif', 'else')):
                # 找到原始缩进级别（应该与 if 相同）
                indent = re.sub(r'^\s+', '', indent)  # 移除所有前导空格
            
            result_lines.append(indent + stripped)
        
        return '\n'.join(result_lines)

    @classmethod
    def get_available_variables(cls) -> Dict[str, str]:
        """
        获取可用的上下文变量说明
        
        Returns:
            变量名: 说明
        """
        return {
            # 价格数据
            "price": "当前价格",
            "open": "开盘价",
            "close": "收盘价",
            "high": "最高价",
            "low": "最低价",
            
            # 成交量
            "volume": "当前成交量",
            "avgVolume": "平均成交量",
            
            # 均线
            "ma5": "5日均线",
            "ma10": "10日均线",
            "ma20": "20日均线",
            "ma60": "60日均线",
            
            # 技术指标
            "rsi": "RSI指标",
            "macd": "MACD值",
            "macd_signal": "MACD信号线",
            "macd_hist": "MACD柱状图",
            "kdj_k": "KDJ-K值",
            "kdj_d": "KDJ-D值",
            "kdj_j": "KDJ-J值",
            
            # 持仓信息
            "position": "当前持仓数量",
            "cash": "可用资金",
            "cost": "持仓成本",
        }
