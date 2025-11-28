"""
Language Detector for Code Generation System.

This module provides functionality to detect target programming languages and
frameworks from specification documents. It analyzes keywords, patterns, and
context to determine the appropriate technology stack for code generation.
"""

import re
from typing import List, Dict, Optional, Any
from .models import SpecificationData, TargetConfig, Language, Framework, LanguageDetectionError


class LanguageDetector:
    """
    Detects target programming language and framework from specifications.

    Analyzes specification content to identify:
    - Primary programming language (Python, JavaScript, TypeScript, HTML, CSS)
    - Framework (React, Angular, Electron, FastAPI, Flask, Django)
    - Multi-language/fullstack applications
    - Version requirements when specified
    """

    # Keyword mappings for language detection
    LANGUAGE_KEYWORDS = {
        Language.PYTHON: {
            "keywords": [
                "python",
                "pip",
                "pytest",
                "django",
                "flask",
                "fastapi",
                "pep 8",
                "pep8",
                "pylint",
                "black",
                "mypy",
                "virtualenv",
                "venv",
                "requirements.txt",
                "pyproject.toml",
                "setup.py",
                "def ",
                "class ",
                "import ",
                "__init__",
                "self.",
                "async def",
                "dataclass",
                "type hint",
                "docstring",
                "unittest",
                "nose",
            ],
            "patterns": [
                r"\bpython\s+\d+\.\d+",
                r"\.py\b",
                r"\bpip\s+install",
                r"\bpytest\b",
                r"\bdef\s+\w+\(",
                r"\bclass\s+\w+:",
                r"from\s+\w+\s+import",
                r"import\s+\w+",
            ],
            "weight": 1.0,
        },
        Language.JAVASCRIPT: {
            "keywords": [
                "javascript",
                "js",
                "node",
                "npm",
                "yarn",
                "webpack",
                "babel",
                "eslint",
                "jest",
                "mocha",
                "chai",
                "express",
                "package.json",
                "node_modules",
                "es6",
                "es2015",
                "ecmascript",
                "function()",
                "const ",
                "let ",
                "var ",
                "arrow function",
                "promise",
                "async/await",
                "callback",
                "closure",
            ],
            "patterns": [
                r"\.js\b",
                r"\bnode\.js\b",
                r"\bnpm\s+install",
                r"\byarn\s+add",
                r"\bpackage\.json\b",
                r"\bfunction\s+\w+\(",
                r"\bconst\s+\w+\s*=",
                r"\blet\s+\w+\s*=",
                r"=>\s*\{",
            ],
            "weight": 1.0,
        },
        Language.TYPESCRIPT: {
            "keywords": [
                "typescript",
                "ts",
                "tsc",
                "tsconfig",
                "type annotation",
                "interface",
                "type",
                "enum",
                "generic",
                "decorator",
                "tsconfig.json",
                "ts-node",
                "type safety",
                "static typing",
                "type guard",
                "union type",
                "intersection type",
            ],
            "patterns": [
                r"\.ts\b",
                r"\.tsx\b",
                r"\btsconfig\.json\b",
                r"\binterface\s+\w+",
                r"\btype\s+\w+\s*=",
                r"\benum\s+\w+",
                r":\s*\w+\s*[=;,\)]",  # Type annotations
                r"<\w+>",  # Generics
            ],
            "weight": 1.2,  # Higher weight as it's more specific
        },
        Language.HTML: {
            "keywords": [
                "html",
                "html5",
                "markup",
                "semantic html",
                "dom",
                "html template",
                "html page",
                "web page",
                "html form",
                "html structure",
                "html element",
                "html tag",
                "html attribute",
                "responsive html",
                "html layout",
            ],
            "patterns": [
                r"\.html\b",
                r"<\w+>",
                r"</\w+>",
                r'<\w+\s+\w+="',
                r"\bhtml5\b",
                r"<!DOCTYPE html>",
                r"<div\b",
                r"<span\b",
                r"<form\b",
            ],
            "weight": 0.8,
        },
        Language.CSS: {
            "keywords": [
                "css",
                "css3",
                "stylesheet",
                "styling",
                "sass",
                "scss",
                "less",
                "tailwind",
                "bootstrap",
                "flexbox",
                "grid",
                "responsive design",
                "media query",
                "css framework",
                "css module",
                "styled-components",
            ],
            "patterns": [
                r"\.css\b",
                r"\.scss\b",
                r"\.sass\b",
                r"\{[^}]*:[^}]*\}",  # CSS rules
                r"@media\b",
                r"flexbox\b",
                r"grid\b",
            ],
            "weight": 0.7,
        },
    }

    # Framework keyword mappings
    FRAMEWORK_KEYWORDS = {
        Framework.REACT: {
            "keywords": [
                "react",
                "jsx",
                "tsx",
                "react component",
                "react hook",
                "usestate",
                "useeffect",
                "usecontext",
                "usereducer",
                "react router",
                "redux",
                "context api",
                "functional component",
                "react native",
                "create-react-app",
                "next.js",
                "gatsby",
                "react testing library",
                "enzyme",
            ],
            "patterns": [
                r"\breact\b",
                r"\.jsx\b",
                r"\.tsx\b",
                r"\buse[A-Z]\w+",  # React hooks
                r"\bReact\.Component",
                r"\bReact\.FC",
                r"<\w+\s*/?>",  # JSX tags
                r"useState\(",
                r"useEffect\(",
            ],
            "weight": 1.5,
            "requires": [Language.JAVASCRIPT, Language.TYPESCRIPT],
        },
        Framework.ANGULAR: {
            "keywords": [
                "angular",
                "ng",
                "angular component",
                "angular service",
                "angular module",
                "angular directive",
                "angular pipe",
                "rxjs",
                "observable",
                "dependency injection",
                "decorator",
                "@component",
                "@injectable",
                "@ngmodule",
                "angular cli",
                "jasmine",
                "karma",
                "protractor",
                "angular material",
            ],
            "patterns": [
                r"\bangular\b",
                r"@Component\(",
                r"@Injectable\(",
                r"@NgModule\(",
                r"@Directive\(",
                r"\.component\.ts\b",
                r"\.service\.ts\b",
                r"\.module\.ts\b",
                r"\bng\s+\w+",
            ],
            "weight": 1.5,
            "requires": [Language.TYPESCRIPT],
        },
        Framework.ELECTRON: {
            "keywords": [
                "electron",
                "desktop app",
                "desktop application",
                "main process",
                "renderer process",
                "ipc",
                "electron app",
                "electron-builder",
                "electron-packager",
                "native app",
                "cross-platform desktop",
                "electron window",
                "electron menu",
                "electron tray",
                "electron dialog",
                "preload script",
            ],
            "patterns": [
                r"\belectron\b",
                r"\bmain\s+process\b",
                r"\brenderer\s+process\b",
                r"\bipc\b",
                r"\bBrowserWindow\b",
                r"\bapp\.on\(",
                r"\bipcMain\b",
                r"\bipcRenderer\b",
                r"electron-builder",
                r"electron-packager",
            ],
            "weight": 1.8,
            "requires": [Language.JAVASCRIPT, Language.TYPESCRIPT],
        },
        Framework.FASTAPI: {
            "keywords": [
                "fastapi",
                "fast api",
                "uvicorn",
                "starlette",
                "pydantic",
                "async api",
                "rest api",
                "api endpoint",
                "path operation",
                "dependency injection",
                "openapi",
                "swagger",
                "async def",
                "@app.get",
                "@app.post",
                "apirouter",
            ],
            "patterns": [
                r"\bfastapi\b",
                r"\bFastAPI\(",
                r"@app\.(get|post|put|delete|patch)",
                r"\bAPIRouter\(",
                r"\buvicorn\b",
                r"\bpydantic\b",
                r"\bBaseModel\b",
            ],
            "weight": 1.5,
            "requires": [Language.PYTHON],
        },
        Framework.FLASK: {
            "keywords": [
                "flask",
                "flask app",
                "flask route",
                "flask blueprint",
                "jinja2",
                "werkzeug",
                "flask-sqlalchemy",
                "flask-login",
                "@app.route",
                "render_template",
                "flask api",
                "flask rest",
            ],
            "patterns": [
                r"\bflask\b",
                r"\bFlask\(",
                r"@app\.route\(",
                r"\brender_template\(",
                r"\bflask-\w+",
                r"\bjinja2\b",
            ],
            "weight": 1.4,
            "requires": [Language.PYTHON],
        },
        Framework.DJANGO: {
            "keywords": [
                "django",
                "django app",
                "django model",
                "django view",
                "django template",
                "django orm",
                "django admin",
                "django rest",
                "django rest framework",
                "drf",
                "manage.py",
                "settings.py",
                "urls.py",
                "models.py",
                "views.py",
                "serializer",
            ],
            "patterns": [
                r"\bdjango\b",
                r"\bmodels\.Model\b",
                r"\bdjango\.db",
                r"\bmanage\.py\b",
                r"\bsettings\.py\b",
                r"\burlpatterns\b",
                r"django-\w+",
            ],
            "weight": 1.4,
            "requires": [Language.PYTHON],
        },
    }

    def __init__(self):
        """Initialize the language detector."""
        self._detection_cache: Dict[str, TargetConfig] = {}

    def detect(self, spec_data: SpecificationData) -> TargetConfig:
        """
        Detect target language and framework from specification data.

        Analyzes the complete specification including requirements, design,
        and tasks to determine the most appropriate technology stack.

        Args:
            spec_data: Parsed specification data

        Returns:
            TargetConfig with detected language, framework, and configuration

        Raises:
            LanguageDetectionError: If language cannot be reliably detected
        """
        try:
            # Combine all text content for analysis
            combined_text = self._combine_spec_text(spec_data)

            # Detect languages with confidence scores
            language_scores = self._score_languages(combined_text)

            # Detect frameworks with confidence scores
            framework_scores = self._score_frameworks(combined_text)

            # Determine primary language
            primary_language = self._select_primary_language(language_scores)

            if not primary_language:
                raise LanguageDetectionError(
                    "Could not detect primary programming language from specification"
                )

            # Determine framework (if any)
            primary_framework = self._select_framework(
                framework_scores, primary_language, language_scores
            )

            # Detect version requirements
            version = self._detect_version(combined_text, primary_language, primary_framework)

            # Build style guide configuration
            style_guide = self._build_style_guide(
                primary_language, primary_framework, combined_text
            )

            # Create target configuration
            target_config = TargetConfig(
                language=primary_language,
                framework=primary_framework,
                version=version,
                style_guide=style_guide,
            )

            return target_config

        except Exception as e:
            if isinstance(e, LanguageDetectionError):
                raise
            raise LanguageDetectionError(
                f"Failed to detect language and framework: {str(e)}"
            ) from e

    def detect_from_keywords(self, text: str) -> List[str]:
        """
        Detect languages and frameworks from text using keyword analysis.

        Performs a simple keyword-based detection without scoring or
        confidence analysis. Useful for quick checks or debugging.

        Args:
            text: Text content to analyze

        Returns:
            List of detected language and framework names
        """
        detected = []
        text_lower = text.lower()

        # Check languages
        for language, config in self.LANGUAGE_KEYWORDS.items():
            for keyword in config["keywords"]:
                if keyword.lower() in text_lower:
                    detected.append(language.value)
                    break

        # Check frameworks
        for framework, config in self.FRAMEWORK_KEYWORDS.items():
            for keyword in config["keywords"]:
                if keyword.lower() in text_lower:
                    detected.append(framework.value)
                    break

        return list(set(detected))  # Remove duplicates

    def detect_multiple_languages(self, spec_data: SpecificationData) -> List[TargetConfig]:
        """
        Detect multiple languages for fullstack applications.

        Identifies scenarios where multiple languages/frameworks are used
        together (e.g., React frontend + Python backend).

        Args:
            spec_data: Parsed specification data

        Returns:
            List of TargetConfig objects for each detected stack component
        """
        combined_text = self._combine_spec_text(spec_data)
        language_scores = self._score_languages(combined_text)
        framework_scores = self._score_frameworks(combined_text)

        configs = []

        # Check for fullstack indicators
        is_fullstack = self._is_fullstack_app(combined_text)

        if is_fullstack:
            # Detect frontend stack
            frontend_langs = [Language.JAVASCRIPT, Language.TYPESCRIPT]
            frontend_frameworks = [Framework.REACT, Framework.ANGULAR]

            for lang in frontend_langs:
                lang_score = language_scores.get(lang, 0)
                if lang_score > 0.3:
                    for fw in frontend_frameworks:
                        if framework_scores.get(fw, 0) > 0.5:
                            configs.append(
                                TargetConfig(
                                    language=lang,
                                    framework=fw,
                                    style_guide=self._build_style_guide(lang, fw, combined_text),
                                )
                            )
                            break
                    if configs:
                        break

            # Detect backend stack
            backend_langs = [Language.PYTHON]
            backend_frameworks = [Framework.FASTAPI, Framework.FLASK, Framework.DJANGO]

            for lang in backend_langs:
                lang_score = language_scores.get(lang, 0)
                if lang_score > 0.3:
                    for fw in backend_frameworks:
                        if framework_scores.get(fw, 0) > 0.3:
                            configs.append(
                                TargetConfig(
                                    language=lang,
                                    framework=fw,
                                    style_guide=self._build_style_guide(lang, fw, combined_text),
                                )
                            )
                            break
                    # If no framework detected, add language only
                    if len(configs) == 1:  # Only frontend added
                        configs.append(
                            TargetConfig(
                                language=lang,
                                style_guide=self._build_style_guide(lang, None, combined_text),
                            )
                        )
                    break

        # If not fullstack or no configs detected, return single config
        if not configs:
            configs.append(self.detect(spec_data))

        return configs

    def _combine_spec_text(self, spec_data: SpecificationData) -> str:
        """Combine all specification text for analysis."""
        parts = []

        # Add requirements
        for req in spec_data.requirements:
            parts.append(req.user_story)
            parts.extend(req.acceptance_criteria)

        # Add design
        parts.append(spec_data.design.overview)
        parts.append(spec_data.design.architecture)

        for component in spec_data.design.components:
            parts.append(component.name)
            parts.append(component.description)

        # Add tasks
        for task in spec_data.tasks:
            parts.append(task.description)
            parts.extend(task.subtasks)

        return " ".join(parts)

    def _score_languages(self, text: str) -> Dict[Language, float]:
        """Score each language based on keyword and pattern matches."""
        scores = {}
        text_lower = text.lower()

        for language, config in self.LANGUAGE_KEYWORDS.items():
            score = 0.0

            # Score keywords
            keyword_matches = sum(
                1 for keyword in config["keywords"] if keyword.lower() in text_lower
            )
            score += keyword_matches * config["weight"]

            # Score patterns
            pattern_matches = sum(
                1 for pattern in config["patterns"] if re.search(pattern, text, re.IGNORECASE)
            )
            score += pattern_matches * config["weight"] * 1.5  # Patterns weighted higher

            scores[language] = score

        # Normalize scores
        max_score = max(scores.values()) if scores.values() else 1.0
        if max_score > 0:
            scores = {lang: score / max_score for lang, score in scores.items()}

        return scores

    def _score_frameworks(self, text: str) -> Dict[Framework, float]:
        """Score each framework based on keyword and pattern matches."""
        scores = {}
        text_lower = text.lower()

        for framework, config in self.FRAMEWORK_KEYWORDS.items():
            score = 0.0

            # Score keywords
            keyword_matches = sum(
                1 for keyword in config["keywords"] if keyword.lower() in text_lower
            )
            score += keyword_matches * config["weight"]

            # Score patterns
            pattern_matches = sum(
                1 for pattern in config["patterns"] if re.search(pattern, text, re.IGNORECASE)
            )
            score += pattern_matches * config["weight"] * 1.5

            scores[framework] = score

        # Normalize scores
        max_score = max(scores.values()) if scores.values() else 1.0
        if max_score > 0:
            scores = {fw: score / max_score for fw, score in scores.items()}

        return scores

    def _select_primary_language(
        self, language_scores: Dict[Language, float]
    ) -> Optional[Language]:
        """Select the primary language based on scores."""
        if not language_scores:
            return None

        # Get language with highest score
        primary = max(language_scores.items(), key=lambda x: x[1])

        # Require minimum confidence threshold
        if primary[1] < 0.1:
            return None

        return primary[0]

    def _select_framework(
        self,
        framework_scores: Dict[Framework, float],
        primary_language: Language,
        language_scores: Dict[Language, float],  # Reserved for future multi-language weighting
    ) -> Optional[Framework]:
        """
        Select framework based on scores and language compatibility.

        Note: language_scores parameter is reserved for future enhancement
        where framework selection may be weighted by multiple language scores.
        """
        if not framework_scores:
            return None

        # Filter frameworks compatible with primary language
        compatible_frameworks = {
            fw: score
            for fw, score in framework_scores.items()
            if self._is_framework_compatible(fw, primary_language)
        }

        if not compatible_frameworks:
            return None

        # Get framework with highest score
        primary = max(compatible_frameworks.items(), key=lambda x: x[1])

        # Require minimum confidence threshold
        if primary[1] < 0.2:
            return None

        return primary[0]

    def _is_framework_compatible(self, framework: Framework, language: Language) -> bool:
        """Check if framework is compatible with language."""
        config = self.FRAMEWORK_KEYWORDS.get(framework)
        if not config or "requires" not in config:
            return True

        return language in config["requires"]

    def _detect_version(
        self, text: str, language: Language, framework: Optional[Framework]
    ) -> Optional[str]:
        """Detect version requirements from text."""
        # Version patterns
        patterns = {
            Language.PYTHON: r"python\s+(\d+\.\d+(?:\.\d+)?|\d+\.\d+\+)",
            Language.JAVASCRIPT: r"(?:node|es)(?:\s+|-)(\d+(?:\.\d+)?|\d+\+)",
            Language.TYPESCRIPT: r"typescript\s+(\d+\.\d+(?:\.\d+)?)",
            Framework.REACT: r"react\s+(\d+\.\d+(?:\.\d+)?)",
            Framework.ANGULAR: r"angular\s+(\d+(?:\.\d+)?)",
            Framework.ELECTRON: r"electron\s+(\d+(?:\.\d+)?)",
        }

        # Try language version first
        if language in patterns:
            match = re.search(patterns[language], text, re.IGNORECASE)
            if match:
                return match.group(1)

        # Try framework version
        if framework and framework in patterns:
            match = re.search(patterns[framework], text, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    def _build_style_guide(
        self, language: Language, framework: Optional[Framework], text: str
    ) -> Dict[str, Any]:
        """Build style guide configuration based on detected stack."""
        style_guide = {}
        text_lower = text.lower()

        if language == Language.PYTHON:
            style_guide = {
                "max_line_length": 88 if "black" in text_lower else 79,
                "use_black": "black" in text_lower,
                "docstring_style": "google" if "google" in text_lower else "numpy",
                "type_hints": "type hint" in text_lower or "typing" in text_lower,
            }

        elif language in [Language.JAVASCRIPT, Language.TYPESCRIPT]:
            style_guide = {
                "use_semicolons": "semicolon" in text_lower,
                "quote_style": "single" if "single quote" in text_lower else "double",
                "indent_size": 2,
                "use_prettier": "prettier" in text_lower,
                "use_eslint": "eslint" in text_lower,
            }

            if language == Language.TYPESCRIPT:
                style_guide["strict_mode"] = "strict" in text_lower

        elif language == Language.HTML:
            style_guide = {
                "semantic_html": "semantic" in text_lower,
                "html5": "html5" in text_lower or "html 5" in text_lower,
                "accessibility": "accessibility" in text_lower or "a11y" in text_lower,
            }

        elif language == Language.CSS:
            style_guide = {
                "use_preprocessor": any(x in text_lower for x in ["sass", "scss", "less"]),
                "use_framework": any(x in text_lower for x in ["tailwind", "bootstrap"]),
                "responsive": "responsive" in text_lower,
            }

        # Add framework-specific style preferences
        if framework == Framework.REACT:
            style_guide["use_functional_components"] = "functional component" in text_lower
            style_guide["use_hooks"] = "hook" in text_lower
            style_guide["use_typescript"] = language == Language.TYPESCRIPT

        elif framework == Framework.ANGULAR:
            style_guide["use_strict_mode"] = True
            style_guide["use_rxjs"] = "rxjs" in text_lower or "observable" in text_lower

        return style_guide

    def _is_fullstack_app(self, text: str) -> bool:
        """Detect if specification describes a fullstack application."""
        fullstack_indicators = [
            "fullstack",
            "full stack",
            "full-stack",
            "frontend and backend",
            "front-end and back-end",
            "web application",
            "web app",
            "api endpoint",
            "rest api",
            "api integration",
            "client and server",
            "client-server",
        ]

        text_lower = text.lower()
        return any(indicator in text_lower for indicator in fullstack_indicators)
