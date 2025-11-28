"""
Flask application for Agent Tools Toolkit GUI.

This module provides a web-based interface for executing and managing
all tools in the toolkit.
"""

from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agent_tools.utils.tool_registry import ToolRegistry

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app():
    """Create and configure the Flask application."""
    # Configura para servir arquivos estáticos do build do React
    frontend_dist = os.path.join(os.path.dirname(__file__), "frontend", "dist")
    app = Flask(__name__, static_folder=frontend_dist, static_url_path="")
    app.secret_key = os.urandom(24)
    CORS(app)

    # Tool registry (não usado diretamente, mas mantido para compatibilidade)
    tool_registry = ToolRegistry()

    # Tool categories
    TOOL_CATEGORIES = {
        "basic": {
            "name": "Ferramentas Básicas",
            "icon": "🔧",
            "tools": [
                "analyze_quality",
                "create_plan",
                "generate_docs",
                "create_requirements",
                "scaffold_test",
                "propose_architecture",
            ],
        },
        "methodology": {
            "name": "Ferramentas Metodológicas",
            "icon": "🎯",
            "tools": [
                "generate_spec",
                "analyze_impact",
                "propose_design",
                "decompose_tasks",
                "execute_safely",
                "validate_implementation",
                "auto_correct",
                "run_methodology",
            ],
        },
    }

    # Tool metadata
    TOOL_METADATA = {
        "analyze_quality": {
            "name": "Quality Tool",
            "description": "Analisa qualidade de código Python",
            "icon": "🔍",
            "params": [
                {
                    "name": "path_to_analyze",
                    "type": "file",
                    "required": True,
                    "label": "Arquivo ou Diretório",
                }
            ],
        },
        "create_plan": {
            "name": "Planning Tool",
            "description": "Cria plano de ação detalhado",
            "icon": "📋",
            "params": [
                {
                    "name": "task_description",
                    "type": "textarea",
                    "required": False,
                    "label": "Descrição da Tarefa",
                },
                {
                    "name": "context_content",
                    "type": "textarea",
                    "required": False,
                    "label": "Contexto Adicional",
                },
            ],
        },
        "generate_docs": {
            "name": "Docs Tool",
            "description": "Gera documentação do projeto",
            "icon": "📚",
            "params": [
                {
                    "name": "project_path",
                    "type": "directory",
                    "required": True,
                    "label": "Diretório do Projeto",
                }
            ],
        },
        "create_requirements": {
            "name": "Requirements Tool",
            "description": "Cria especificação de requisitos",
            "icon": "📝",
            "params": [
                {
                    "name": "task_description",
                    "type": "textarea",
                    "required": True,
                    "label": "Descrição da Tarefa",
                }
            ],
        },
        "scaffold_test": {
            "name": "Testing Tool",
            "description": "Gera esqueleto de testes",
            "icon": "🧪",
            "params": [
                {
                    "name": "source_file_path",
                    "type": "file",
                    "required": True,
                    "label": "Arquivo de Código",
                }
            ],
        },
        "propose_architecture": {
            "name": "Architecture Tool",
            "description": "Propõe arquitetura de software",
            "icon": "🏗️",
            "params": [
                {
                    "name": "requirements_spec",
                    "type": "textarea",
                    "required": True,
                    "label": "Especificação de Requisitos",
                }
            ],
        },
        "generate_spec": {
            "name": "Spec Tool",
            "description": "Gera especificações estruturadas",
            "icon": "📋",
            "params": [
                {
                    "name": "description",
                    "type": "textarea",
                    "required": True,
                    "label": "Descrição do Sistema",
                }
            ],
        },
        "analyze_impact": {
            "name": "Impact Analysis",
            "description": "Analisa impacto de mudanças",
            "icon": "🔍",
            "params": [
                {
                    "name": "requirements_content",
                    "type": "textarea",
                    "required": True,
                    "label": "Requisitos",
                },
                {
                    "name": "codebase_context",
                    "type": "textarea",
                    "required": False,
                    "label": "Contexto do Código",
                },
            ],
        },
        "propose_design": {
            "name": "Design Tool",
            "description": "Gera documento de design técnico",
            "icon": "🎨",
            "params": [
                {
                    "name": "requirements_content",
                    "type": "textarea",
                    "required": True,
                    "label": "Requisitos",
                },
                {
                    "name": "impact_analysis",
                    "type": "textarea",
                    "required": False,
                    "label": "Análise de Impacto",
                },
            ],
        },
        "decompose_tasks": {
            "name": "Task Decomposition",
            "description": "Decompõe design em tarefas",
            "icon": "📝",
            "params": [
                {
                    "name": "design_document",
                    "type": "textarea",
                    "required": True,
                    "label": "Documento de Design",
                }
            ],
        },
        "execute_safely": {
            "name": "Sandbox Executor",
            "description": "Executa código de forma segura",
            "icon": "🔒",
            "params": [
                {"name": "code", "type": "code", "required": True, "label": "Código Python"},
                {"name": "context", "type": "textarea", "required": False, "label": "Contexto"},
            ],
        },
        "validate_implementation": {
            "name": "Validation Tool",
            "description": "Valida implementação",
            "icon": "✅",
            "params": [
                {
                    "name": "task_description",
                    "type": "textarea",
                    "required": True,
                    "label": "Descrição da Tarefa",
                },
                {
                    "name": "implementation_code",
                    "type": "code",
                    "required": True,
                    "label": "Código da Implementação",
                },
            ],
        },
        "auto_correct": {
            "name": "Self Correction",
            "description": "Auto-correção de código",
            "icon": "🔧",
            "params": [
                {
                    "name": "error_info",
                    "type": "textarea",
                    "required": True,
                    "label": "Informação do Erro",
                },
                {
                    "name": "original_code",
                    "type": "code",
                    "required": True,
                    "label": "Código Original",
                },
            ],
        },
        "run_methodology": {
            "name": "Methodology Conductor",
            "description": "Executa ciclo completo de desenvolvimento",
            "icon": "🔄",
            "params": [
                {
                    "name": "initial_request",
                    "type": "textarea",
                    "required": True,
                    "label": "Requisição Inicial",
                }
            ],
        },
    }

    @app.route("/")
    def index():
        """Serve the React application."""
        return app.send_static_file("index.html")

    @app.route("/api/tools")
    def get_tools():
        """Get all available tools."""
        tools = []
        for category_id, category_data in TOOL_CATEGORIES.items():
            for tool_id in category_data["tools"]:
                if tool_id in TOOL_METADATA:
                    tool_info = TOOL_METADATA[tool_id].copy()
                    tool_info["id"] = tool_id
                    tool_info["category"] = category_id
                    tools.append(tool_info)

        return jsonify({"tools": tools})

    @app.route("/api/tool/<tool_id>")
    def get_tool(tool_id):
        """Get specific tool information."""
        if tool_id not in TOOL_METADATA:
            return jsonify({"error": "Tool not found"}), 404

        tool_info = TOOL_METADATA[tool_id].copy()
        tool_info["id"] = tool_id

        return jsonify(tool_info)

    @app.route("/api/execute/<tool_id>", methods=["POST"])
    def execute_tool(tool_id):
        """Execute a tool with provided parameters."""
        try:
            # Get parameters from request
            params = request.json or {}

            logger.info(f"Executing tool: {tool_id} with params: {list(params.keys())}")

            # Import and execute the appropriate tool
            result = _execute_tool_function(tool_id, params)

            # Store in session history
            if "history" not in session:
                session["history"] = []
            if "artifacts" not in session:
                session["artifacts"] = []

            timestamp = datetime.now().isoformat()
            result_str = str(result)

            # Add to history
            session["history"].append(
                {
                    "tool_id": tool_id,
                    "tool_name": TOOL_METADATA.get(tool_id, {}).get("name", tool_id),
                    "timestamp": timestamp,
                    "params": params,
                    "success": True,
                }
            )

            # Add to artifacts
            artifact_id = len(session["artifacts"])
            session["artifacts"].append(
                {
                    "id": artifact_id,
                    "tool_id": tool_id,
                    "tool_name": TOOL_METADATA.get(tool_id, {}).get("name", tool_id),
                    "timestamp": timestamp,
                    "content": result_str,
                    "size": len(result_str),
                    "params": params,
                }
            )

            return jsonify(
                {
                    "success": True,
                    "result": result_str,
                    "tool": tool_id,
                    "timestamp": timestamp,
                    "artifact_id": artifact_id,
                }
            )

        except Exception as e:
            logger.error(f"Error executing tool {tool_id}: {e}", exc_info=True)

            return (
                jsonify(
                    {
                        "success": False,
                        "error": str(e),
                        "tool": tool_id,
                        "timestamp": datetime.now().isoformat(),
                    }
                ),
                500,
            )

    @app.route("/api/history")
    def get_history():
        """Get execution history."""
        history = session.get("history", [])
        return jsonify({"history": history})

    @app.route("/api/history/clear", methods=["POST"])
    def clear_history():
        """Clear execution history."""
        session["history"] = []
        session["artifacts"] = []
        return jsonify({"success": True})

    @app.route("/api/artifacts")
    def get_artifacts():
        """Get all artifacts from current session."""
        artifacts = session.get("artifacts", [])
        return jsonify({"artifacts": artifacts})

    @app.route("/api/artifact/<int:artifact_id>")
    def get_artifact(artifact_id):
        """Get specific artifact by ID."""
        artifacts = session.get("artifacts", [])
        if 0 <= artifact_id < len(artifacts):
            return jsonify(artifacts[artifact_id])
        return jsonify({"error": "Artifact not found"}), 404

    @app.route("/api/artifact/<int:artifact_id>/download")
    def download_artifact(artifact_id):
        """Download artifact as file."""
        from flask import Response

        artifacts = session.get("artifacts", [])
        if 0 <= artifact_id < len(artifacts):
            artifact = artifacts[artifact_id]

            # Determine file extension based on tool
            ext_map = {
                "create_plan": ".yaml",
                "generate_docs": ".md",
                "create_requirements": ".yaml",
                "scaffold_test": ".py",
                "propose_architecture": ".md",
                "generate_spec": ".md",
                "propose_design": ".md",
                "decompose_tasks": ".md",
                "validate_implementation": ".txt",
                "auto_correct": ".py",
            }

            tool_id = artifact.get("tool_id", "")
            ext = ext_map.get(tool_id, ".txt")
            filename = f"{artifact.get('tool_name', 'artifact').replace(' ', '_')}_{artifact.get('timestamp', '').replace(':', '-').replace('.', '-')}{ext}"

            return Response(
                artifact.get("content", ""),
                mimetype="text/plain",
                headers={"Content-Disposition": f"attachment; filename={filename}"},
            )

        return jsonify({"error": "Artifact not found"}), 404

    @app.route("/api/fs/list")
    def list_files():
        """List files and directories for the file explorer."""
        try:
            base_path_str = request.args.get("path", ".")
            base_path = Path(base_path_str).resolve()

            # Security check: ensure the path is within the project directory or a safe root
            # For simplicity, we'll use the current working directory as the root.
            safe_root = Path.cwd().resolve()
            if not str(base_path).startswith(str(safe_root)):
                return (
                    jsonify({"error": "Access denied: Path is outside the allowed directory."}),
                    403,
                )

            items = []
            for item in base_path.iterdir():
                items.append({"name": item.name, "path": str(item), "is_directory": item.is_dir()})
            return jsonify(items)
        except Exception as e:
            logger.error(f"Error listing files for path '{base_path_str}': {e}", exc_info=True)
            return jsonify({"error": str(e)}), 500

    def _execute_tool_function(tool_id: str, params: Dict[str, Any]) -> Any:
        """Execute the actual tool function."""
        # Import the appropriate module and function
        if tool_id == "analyze_quality":
            from agent_tools.tools.quality_tool import analyze_code_quality

            return analyze_code_quality(params.get("path_to_analyze"))

        elif tool_id == "create_plan":
            from agent_tools.tools.planning_tool import create_action_plan

            return create_action_plan(
                task_description=params.get("task_description"),
                context_content=params.get("context_content"),
            )

        elif tool_id == "generate_docs":
            from agent_tools.tools.docs_tool import generate_project_documentation

            return generate_project_documentation(params.get("project_path"))

        elif tool_id == "create_requirements":
            from agent_tools.tools.requirements_tool import create_requirements_spec

            return create_requirements_spec(params.get("task_description"))

        elif tool_id == "scaffold_test":
            from agent_tools.tools.testing_tool import scaffold_test_file

            return scaffold_test_file(params.get("source_file_path"))

        elif tool_id == "propose_architecture":
            from agent_tools.tools.architecture_tool import propose_architecture

            return propose_architecture(requirements_spec=params.get("requirements_spec"))

        elif tool_id == "generate_spec":
            from agent_tools.methodology.spec_tool import generate_spec

            return generate_spec(params.get("description"))

        elif tool_id == "analyze_impact":
            from agent_tools.methodology.impact_analysis_tool import analyze_impact

            return analyze_impact(
                requirements_content=params.get("requirements_content"),
                codebase_context=params.get("codebase_context"),
            )

        elif tool_id == "propose_design":
            from agent_tools.methodology.design_tool import propose_design

            return propose_design(
                requirements_content=params.get("requirements_content"),
                impact_analysis=params.get("impact_analysis"),
            )

        elif tool_id == "decompose_tasks":
            from agent_tools.methodology.task_decomposition_tool import decompose_into_tasks

            return decompose_into_tasks(params.get("design_document"))

        elif tool_id == "execute_safely":
            from agent_tools.methodology.sandbox_executor import execute_safely

            return execute_safely(code=params.get("code"), context=params.get("context"))

        elif tool_id == "validate_implementation":
            from agent_tools.methodology.validation_tool import validate_implementation

            return validate_implementation(
                task_description=params.get("task_description"),
                implementation_code=params.get("implementation_code"),
            )

        elif tool_id == "auto_correct":
            from agent_tools.methodology.self_correction_tool import auto_correct

            return auto_correct(
                error_info=params.get("error_info"), original_code=params.get("original_code")
            )

        elif tool_id == "run_methodology":
            from agent_tools.methodology.conductor import run_development_cycle

            return run_development_cycle(params.get("initial_request"))

        else:
            raise ValueError(f"Unknown tool: {tool_id}")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
