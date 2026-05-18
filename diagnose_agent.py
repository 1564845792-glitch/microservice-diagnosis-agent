import json
from typing import Dict, Any

# 假设这里引入了你所使用的 LLM 客户端 (如 OpenAI, Gemini 等)
# from openai import OpenAI
# client = OpenAI(api_key="your_api_key")

# ==========================================
# 第一部分：定义 Agent 需要调用的外部工具 (Tools)
# ==========================================
class DevOpsTools:
    @staticmethod
    def get_trace_logs(trace_id: str) -> str:
        """模拟调用 SkyWalking/Jaeger 获取链路日志"""
        print(f"[Tool] 正在拉取 TraceID: {trace_id} 的链路日志...")
        return "{'service': 'order-service', 'error': 'NullPointerException at OrderController.java:45', 'db_latency': '5000ms'}"

    @staticmethod
    def query_codebase_rag(keyword: str) -> str:
        """模拟从本地代码知识库 (RAG) 检索相关代码片段"""
        print(f"[Tool] 正在向量数据库中检索代码关键字: {keyword}...")
        return "class OrderController { \n 44: User user = userService.getUser(id); \n 45: String level = user.getVipLevel(); \n}"

    @staticmethod
    def get_git_blame(file_path: str, line_number: int) -> str:
        """模拟调用 GitLab API 获取某行代码的提交记录"""
        print(f"[Tool] 正在追溯 {file_path} 第 {line_number} 行的 Git 记录...")
        return "Commit: 8a9b2c, Author: ZhangSan, Message: 'feat: 增加用户 VIP 等级校验'"

# ==========================================
# 第二部分：定义三个核心 Agent
# ==========================================
class MicroserviceDiagnosisSystem:
    def __init__(self):
        self.tools = DevOpsTools()
        # 实际开发中，这里应初始化你的 LLM 客户端

    def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """
        模拟 LLM 的基础调用。
        实际代码中，这里会通过 API 向大模型发送请求并获取回复。
        """
        # 这是一个 Mock 的 LLM 返回结果，用于展示数据流
        if "日志嗅探" in system_prompt:
            return json.dumps({"trace_id": "T-10086", "error_type": "NullPointerException", "target_service": "order-service"})
        elif "代码追溯" in system_prompt:
            return json.dumps({"root_cause": "userService.getUser 返回了 null，导致下一行 getVipLevel 触发空指针", "fault_commit": "8a9b2c"})
        elif "修复建议" in system_prompt:
            return "建议在第 45 行前增加空值校验：\n`if (user != null) { String level = user.getVipLevel(); } else { // 兜底逻辑 }`"
        return "{}"

    def log_sniffer_agent(self, alert_message: str) -> Dict[str, Any]:
        """Agent 1: 日志嗅探与初步分析"""
        print("\n--- [Agent 1] 日志嗅探 Agent 启动 ---")
        prompt = f"告警信息：{alert_message}。请提取关键 TraceID 和报错服务。"
        
        # 1. 提取告警中的 TraceID
        analysis_result = self._call_llm("你是一个日志嗅探专家...", prompt)
        parsed_alert = json.loads(analysis_result)
        
        # 2. 调用工具获取完整日志
        full_logs = self.tools.get_trace_logs(parsed_alert.get("trace_id"))
        
        parsed_alert["full_logs"] = full_logs
        return parsed_alert

    def code_tracer_agent(self, log_context: Dict[str, Any]) -> Dict[str, Any]:
        """Agent 2: 代码追溯与根因推理 (RAG + 长链推理)"""
        print("\n--- [Agent 2] 代码追溯 Agent 启动 ---")
        error_logs = log_context.get("full_logs")
        
        # 1. 根据日志报错定位代码 (Tool-use: RAG)
        code_snippet = self.tools.query_codebase_rag(error_logs)
        
        # 2. 追溯是谁改坏的代码 (Tool-use: Git)
        git_info = self.tools.get_git_blame("OrderController.java", 45)
        
        # 3. 让大模型综合推理根因
        prompt = f"报错日志: {error_logs}\n相关代码: {code_snippet}\nGit提交: {git_info}\n请分析根本原因。"
        root_cause_analysis = self._call_llm("你是一个资深后端架构师，负责代码追溯...", prompt)
        
        return json.loads(root_cause_analysis)

    def fix_proposal_agent(self, root_cause_info: Dict[str, Any]) -> str:
        """Agent 3: 给出修复代码并生成 PR 建议"""
        print("\n--- [Agent 3] 修复建议 Agent 启动 ---")
        
        prompt = f"根因分析结果: {json.dumps(root_cause_info)}\n请生成修复代码和操作建议。"
        fix_suggestion = self._call_llm("你是一个严谨的高级开发工程师，负责编写修复代码...", prompt)
        
        return fix_suggestion

    # ==========================================
    # 第三部分：主控逻辑流 (编排 Agent)
    # ==========================================
    def process_alert(self, alert_message: str):
        print(f"🔴 接收到线上告警: {alert_message}")
        
        # 步骤 1: 日志嗅探
        log_context = self.log_sniffer_agent(alert_message)
        
        # 步骤 2: 代码根因追溯
        root_cause = self.code_tracer_agent(log_context)
        
        # 步骤 3: 产出修复方案
        fix_plan = self.fix_proposal_agent(root_cause)
        
        print("\n================ 最终诊断报告 ================")
        print(f"⚠️ 根因定位: {root_cause.get('root_cause')}")
        print(f"👤 责任追踪: 引入问题的 Commit 是 {root_cause.get('fault_commit')}")
        print(f"🛠️ 修复建议:\n{fix_plan}")
        print("==============================================")

# 运行测试
if __name__ == "__main__":
    system = MicroserviceDiagnosisSystem()
    system.process_alert("[P2告警] order-service 接口 /api/v1/order/create 错误率激增至 5%，TraceID: T-10086")