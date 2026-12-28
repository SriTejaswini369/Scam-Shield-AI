from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from bson import ObjectId
from functools import wraps

import jwt
import os
import re
import joblib

from io import BytesIO
from pypdf import PdfReader
from docx import Document


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://127.0.0.1:8080",
                "http://localhost:8080",
                "https://scam-shield-ai-frontend.onrender.com"
            ]
        }
    }
)


# ==========================================
# FILE UPLOAD ERROR HANDLER
# ==========================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "message": "File is too large. Maximum allowed size is 10 MB."
    }), 413
# ==========================================
# GLOBAL API ERROR HANDLERS
# ==========================================

@app.errorhandler(400)
def handle_bad_request(error):
    return jsonify({
        "success": False,
        "message": "Bad request. Please check your input."
    }), 400


@app.errorhandler(401)
def handle_unauthorized(error):
    return jsonify({
        "success": False,
        "message": "Authentication required. Please log in."
    }), 401


@app.errorhandler(403)
def handle_forbidden(error):
    return jsonify({
        "success": False,
        "message": "Access forbidden."
    }), 403


@app.errorhandler(404)
def handle_not_found(error):
    return jsonify({
        "success": False,
        "message": "The requested resource was not found."
    }), 404


@app.errorhandler(405)
def handle_method_not_allowed(error):
    return jsonify({
        "success": False,
        "message": "HTTP method not allowed."
    }), 405


@app.errorhandler(500)
def handle_internal_error(error):
    app.logger.error("Internal server error: %s", error)

    return jsonify({
        "success": False,
        "message": "Internal server error. Please try again later."
    }), 500

# ==========================================
# MONGODB CONNECTION
# ==========================================

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")

if not MONGO_URI or not DATABASE_NAME:
    raise ValueError(
        "MongoDB configuration is missing in backend/.env"
    )

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client[DATABASE_NAME]

users_collection = db["users"]
analyses_collection = db["analyses"]
company_verifications_collection = db["company_verifications"]

users_collection.create_index("email", unique=True)

analyses_collection.create_index(
    [("user_id", 1), ("created_at", -1)]
)

company_verifications_collection.create_index(
    [("user_id", 1), ("created_at", -1)]
)


# ==========================================
# LOAD TRAINED AI MODEL
# ==========================================

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml_model",
    "saved",
    "job_scam_pipeline.joblib"
)

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        f"Trained AI model not found: {MODEL_PATH}"
    )

ai_model = joblib.load(MODEL_PATH)

print("Scam Shield AI Model Loaded Successfully!")


# ==========================================
# JWT CONFIGURATION
# ==========================================

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = "HS256"

if not JWT_SECRET:
    raise ValueError("JWT_SECRET is missing in backend/.env")


def generate_token(user_id):

    payload = {
        "user_id": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=24)
    }

    return jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )


# ==========================================
# AUTHENTICATION DECORATOR
# ==========================================

def token_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        auth_header = request.headers.get(
            "Authorization", ""
        )

        if not auth_header.startswith("Bearer "):

            return jsonify({
                "message": "Authentication required"
            }), 401

        token = auth_header.split(" ", 1)[1]

        try:

            payload = jwt.decode(
                token,
                JWT_SECRET,
                algorithms=[JWT_ALGORITHM]
            )

            user_id = ObjectId(payload["user_id"])

            user = users_collection.find_one({
                "_id": user_id
            })

            if not user:

                return jsonify({
                    "message": "User not found"
                }), 404

            request.current_user = user

        except jwt.InvalidTokenError:

            return jsonify({
                "message": "Invalid or expired token"
            }), 401

        except (ValueError, KeyError, TypeError):

            return jsonify({
                "message": "Invalid authentication token"
            }), 401

        return function(*args, **kwargs)

    return wrapper


# ==========================================
# WARNING KEYWORD DETECTION
# ==========================================

def is_real_warning(text, keyword):

    """
    Detects warning keywords while checking for
    nearby negation such as:
    - No registration fee
    - No security deposit
    - No payment required

    This is a simple text rule, not full natural
    language understanding.
    """

    escaped_keyword = re.escape(keyword)

    pattern = re.compile(
        r"\b" + escaped_keyword + r"\b",
        re.IGNORECASE
    )

    matches = list(pattern.finditer(text))

    if not matches:
        return False

    negation_words = [
        "no",
        "not",
        "never",
        "without",
        "free from",
        "does not",
        "do not",
        "doesn't",
        "don't",
        "isn't",
        "aren't"
    ]

    for match in matches:

        start = max(0, match.start() - 50)
        end = min(len(text), match.end() + 25)

        words_before = text[start:match.start()].lower()

        words_after = text[match.end():end].lower()

        negated_before = any(
            re.search(
                r"\b" + re.escape(word) + r"\b",
                words_before
            )
            for word in negation_words
        )

        # Handle statements such as:
        # "Registration fee is not required"

        negated_after = bool(
            re.search(
                r"\b("
                r"is not required|"
                r"isn't required|"
                r"not required|"
                r"not needed|"
                r"not applicable|"
                r"is waived|"
                r"will not be charged|"
                r"will not be collected"
                r")\b",
                words_after
            )
        )

        if not negated_before and not negated_after:

            return True

    return False


# ==========================================
# HOME ROUTE
# ==========================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Welcome to Scam Shield AI Backend",
        "status": "Running"
    })


# ==========================================
# DATABASE TEST
# ==========================================

@app.route("/api/test", methods=["GET"])
def test_database():

    try:

        client.admin.command("ping")

        return jsonify({
            "message": "MongoDB connected successfully",
            "database": DATABASE_NAME
        }), 200

    except Exception:

        app.logger.exception("Database connection error")

        return jsonify({
            "message": "MongoDB connection failed"
        }), 500


# ==========================================
# USER REGISTRATION
# ==========================================

@app.route("/api/auth/register", methods=["POST"])
def register():

    try:

        data = request.get_json(silent=True) or {}

        name = str(data.get("name", "")).strip()
        email = str(data.get("email", "")).strip().lower()
        password = data.get("password", "")
        confirm_password = data.get("confirmPassword", "")

        if not name or not email or not password:

            return jsonify({
                "message": "All fields are required"
            }), 400

        if not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):

            return jsonify({
                "message": "Enter a valid email address"
            }), 400

        if len(password) < 8:

            return jsonify({
                "message": "Password must contain at least 8 characters"
            }), 400

        if confirm_password and password != confirm_password:

            return jsonify({
                "message": "Passwords do not match"
            }), 400

        existing_user = users_collection.find_one({
            "email": email
        })

        if existing_user:

            return jsonify({
                "message": "Email already registered. Please login."
            }), 409

        hashed_password = generate_password_hash(password)

        user = {
            "name": name,
            "email": email,
            "password": hashed_password,
            "created_at": datetime.now(timezone.utc)
        }

        result = users_collection.insert_one(user)

        return jsonify({
            "message": "Registration successful",
            "user_id": str(result.inserted_id)
        }), 201

    except Exception:

        app.logger.exception("Registration error")

        return jsonify({
            "message": "Registration failed"
        }), 500


# ==========================================
# USER LOGIN
# ==========================================

@app.route("/api/auth/login", methods=["POST"])
def login():

    try:

        data = request.get_json(silent=True) or {}

        email = str(data.get("email", "")).strip().lower()
        password = data.get("password", "")

        if not email or not password:

            return jsonify({
                "message": "Email and password are required"
            }), 400

        user = users_collection.find_one({
            "email": email
        })

        if not user:

            return jsonify({
                "message": "Invalid email or password"
            }), 401

        if not check_password_hash(user["password"], password):

            return jsonify({
                "message": "Invalid email or password"
            }), 401

        token = generate_token(user["_id"])

        return jsonify({
            "message": "Login successful",
            "token": token,
            "user": {
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"]
            }
        }), 200

    except Exception:

        app.logger.exception("Login error")

        return jsonify({
            "message": "Login failed"
        }), 500


# ==========================================
# USER PROFILE
# ==========================================

@app.route("/api/auth/profile", methods=["GET"])
@token_required
def profile():

    user = request.current_user

    return jsonify({
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"]
        }
    }), 200


# ==========================================
# JOB DOCUMENT UPLOAD
# ==========================================

@app.route("/api/upload", methods=["POST"])
@token_required
def upload_job_file():

    try:

        if "file" not in request.files:

            return jsonify({
                "message": "Please select a file"
            }), 400

        uploaded_file = request.files["file"]

        if not uploaded_file.filename:

            return jsonify({
                "message": "No file selected"
            }), 400

        filename = uploaded_file.filename.lower()

        allowed_extensions = [
            ".pdf",
            ".docx",
            ".txt"
        ]

        if not any(
            filename.endswith(ext)
            for ext in allowed_extensions
        ):

            return jsonify({
                "message": "Only PDF, DOCX and TXT files are supported"
            }), 400

        file_bytes = uploaded_file.read()

        if not file_bytes:

            return jsonify({
                "message": "The uploaded file is empty"
            }), 400

        extracted_text = ""

        if filename.endswith(".pdf"):

            pdf = PdfReader(BytesIO(file_bytes))

            if pdf.is_encrypted:

                return jsonify({
                    "message": "Password-protected PDFs are not supported"
                }), 400

            if len(pdf.pages) > 100:

                return jsonify({
                    "message": "PDF cannot contain more than 100 pages"
                }), 400

            for page in pdf.pages:

                extracted_text += (
                    page.extract_text() or ""
                ) + "\n"

        elif filename.endswith(".docx"):

            document = Document(BytesIO(file_bytes))

            extracted_text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

            for table in document.tables:

                for row in table.rows:

                    extracted_text += "\n" + " ".join(
                        cell.text
                        for cell in row.cells
                    )

        elif filename.endswith(".txt"):

            extracted_text = file_bytes.decode(
                "utf-8-sig",
                errors="replace"
            )

        extracted_text = extracted_text.strip()

        if not extracted_text:

            return jsonify({
                "message": (
                    "No readable text found. "
                    "Scanned PDFs and images require OCR support."
                )
            }), 400

        extracted_text = extracted_text[:100000]

        return jsonify({
            "message": "File uploaded and text extracted successfully",
            "filename": uploaded_file.filename,
            "extracted_text": extracted_text
        }), 200

    except Exception:

        app.logger.exception("File upload error")

        return jsonify({
            "message": "Unable to read this file"
        }), 500


# ==========================================
# AI JOB SCAM ANALYSIS
# ==========================================

@app.route("/api/analyze", methods=["POST"])
@token_required
def analyze_job():

    try:

        data = request.get_json(silent=True) or {}

        job_title = str(data.get("job_title", "")).strip()
        company_name = str(data.get("company_name", "")).strip()
        location = str(data.get("location", "")).strip()
        salary = str(data.get("salary", "")).strip()
        employment_type = str(data.get("employment_type", "")).strip()
        job_url = str(data.get("job_url", "")).strip()
        job_description = str(data.get("job_description", "")).strip()

        fee_requested = str(
            data.get("fee_requested", "unknown")
        ).lower().strip()

        payment_requested = str(
            data.get("payment_requested", "unknown")
        ).lower().strip()

        if not job_title or not job_description:

            return jsonify({
                "message": "Job title and job description are required"
            }), 400

        if fee_requested not in ["yes", "no", "unknown"]:

            return jsonify({
                "message": "Invalid fee selection"
            }), 400

        if payment_requested not in ["yes", "no", "unknown"]:

            return jsonify({
                "message": "Invalid payment selection"
            }), 400

        analysis_text = " ".join([
            job_title,
            company_name,
            location,
            salary,
            employment_type,
            job_url,
            job_description
        ])

        prediction = str(
            ai_model.predict([analysis_text])[0]
        )

        probabilities = ai_model.predict_proba(
            [analysis_text]
        )[0]

        classes = ai_model.classes_

        probability_map = {
            str(label): float(probability)
            for label, probability in zip(classes, probabilities)
        }

        fraudulent_probability = probability_map.get(
            "fraudulent", 0
        )

        suspicious_probability = probability_map.get(
            "suspicious", 0
        )

        warning_reasons = []

        if fee_requested == "yes":

            warning_reasons.append(
                "The opportunity requests a registration or application fee."
            )

        if payment_requested == "yes":

            warning_reasons.append(
                "The opportunity requests an advance payment or deposit."
            )

        combined_text = analysis_text.lower()

        warning_keywords = [
            "guaranteed job",
            "guaranteed placement",
            "no interview",
            "pay registration fee",
            "advance payment",
            "joining deposit",
            "refundable deposit",
            "pay to secure",
            "otp",
            "bank account details"
        ]

        for keyword in warning_keywords:

            if is_real_warning(combined_text, keyword):

                reason = (
                    f"Potential warning sign detected: '{keyword}'."
                )

                if reason not in warning_reasons:

                    warning_reasons.append(reason)

        risk_score = (
            fraudulent_probability * 100
            + suspicious_probability * 60
        )

        if fee_requested == "yes":
            risk_score += 20

        if payment_requested == "yes":
            risk_score += 25

        risk_score += min(
            len(warning_reasons) * 3,
            12
        )

        risk_score = min(
            round(risk_score, 2),
            100
        )

        if risk_score >= 60:

            risk_level = "High Risk"

            message = (
                "Several serious warning signs were detected. "
                "Verify the opportunity independently before proceeding."
            )

        elif risk_score >= 30:

            risk_level = "Needs Verification"

            message = (
                "Some suspicious indicators were detected. "
                "Verify the company and offer before accepting."
            )

        else:

            risk_level = "Low Risk"

            message = (
                "Fewer warning signs were detected. "
                "Still verify the employer before sharing personal information."
            )

        safety_advice = [
            "Never pay money to secure a job without independently verifying the employer.",
            "Check the company's official website and contact information.",
            "Never share OTPs, passwords or sensitive banking information.",
            "Verify the offer through official company communication channels."
        ]

        report = {
            "user_id": request.current_user["_id"],
            "job_title": job_title,
            "company_name": company_name,
            "location": location,
            "salary": salary,
            "employment_type": employment_type,
            "job_url": job_url,
            "job_description": job_description,
            "fee_requested": fee_requested,
            "payment_requested": payment_requested,
            "prediction": prediction,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "warning_reasons": warning_reasons,
            "safety_advice": safety_advice,
            "model_probabilities": probability_map,
            "created_at": datetime.now(timezone.utc)
        }

        result = analyses_collection.insert_one(report)

        return jsonify({
            "message": message,
            "analysis_id": str(result.inserted_id),
            "prediction": prediction,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "warning_reasons": warning_reasons,
            "safety_advice": safety_advice,
            "model_probabilities": probability_map
        }), 200

    except Exception:

        app.logger.exception("Job analysis error")

        return jsonify({
            "message": "Unable to analyze this job. Please try again."
        }), 500


# ==========================================
# COMPANY VERIFICATION
# ==========================================

@app.route("/api/verify-company", methods=["POST"])
@token_required
def verify_company():

    try:

        data = request.get_json(silent=True) or {}

        company_name = str(
            data.get("company_name", "")
        ).strip()

        website = str(
            data.get("website", "")
        ).strip()

        email = str(
            data.get("email", "")
        ).strip().lower()

        job_offer = str(
            data.get("job_offer", "")
        ).strip()

        if not company_name:

            return jsonify({
                "message": "Company name is required"
            }), 400

        # WEBSITE VALIDATION

        if website:

            website_pattern = (
                r"^https?://"
                r"[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
                r"(:[0-9]+)?"
                r"(/[^\s]*)?$"
            )

            if not re.fullmatch(website_pattern, website):

                return jsonify({
                    "message": "Enter a valid website URL beginning with http:// or https://"
                }), 400

        # EMAIL VALIDATION

        if email:

            if not re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                email
            ):

                return jsonify({
                    "message": "Enter a valid company email address"
                }), 400

        # PREPARE COMPANY INFORMATION

        verification_text = " ".join([
            company_name,
            website,
            email,
            job_offer
        ])

        combined_text = verification_text.lower()

        # AI PREDICTION

        prediction = str(
            ai_model.predict([verification_text])[0]
        )

        probabilities = ai_model.predict_proba(
            [verification_text]
        )[0]

        classes = ai_model.classes_

        probability_map = {
            str(label): float(probability)
            for label, probability in zip(
                classes,
                probabilities
            )
        }

        fraudulent_probability = probability_map.get(
            "fraudulent", 0
        )

        suspicious_probability = probability_map.get(
            "suspicious", 0
        )

        # WARNING DETECTION

        warning_reasons = []

        warning_keywords = [
            "registration fee",
            "application fee",
            "security deposit",
            "advance payment",
            "refundable deposit",
            "no interview",
            "guaranteed job",
            "guaranteed placement",
            "pay to secure",
            "otp",
            "bank details",
            "joining fee",
            "training fee",
            "processing fee"
        ]

        for keyword in warning_keywords:

            if is_real_warning(combined_text, keyword):

                warning_reasons.append(
                    f"Potential warning sign detected: '{keyword}'."
                )

        # WEBSITE CHECK

        if not website:

            warning_reasons.append(
                "No company website was provided."
            )

        # EMAIL CHECK

        free_email_domains = [
            "gmail.com",
            "yahoo.com",
            "outlook.com",
            "hotmail.com",
            "rediffmail.com"
        ]

        if email:

            email_domain = email.split("@")[-1]

            if email_domain in free_email_domains:

                warning_reasons.append(
                    "A free email service was provided instead of a company-domain email."
                )

        else:

            warning_reasons.append(
                "No company email address was provided."
            )

        # MODEL RISK SCORE

        model_risk_score = (
            fraudulent_probability * 100
            + suspicious_probability * 60
        )

        risk_score = model_risk_score

        # ADD WARNING POINTS

        risk_score += min(
            len(warning_reasons) * 3,
            12
        )

        # MODEL-ONLY HIGH RISK IS NOT CONFIRMED FRAUD.
        # WITHOUT OTHER DETECTED WARNINGS, CAP AT 59.

        if not warning_reasons:

            risk_score = min(
                risk_score,
                59
            )

        risk_score = min(
            round(risk_score, 2),
            100
        )

        # RISK LEVEL

        if risk_score >= 60:

            risk_level = "High Risk"

            message = (
                "Several warning signs were identified. "
                "Verify the company independently before proceeding."
            )

        elif risk_score >= 30:

            risk_level = "Needs Verification"

            message = (
                "Some indicators require further checking. "
                "Verify the company through independent official sources."
            )

        else:

            risk_level = "Low Risk"

            message = (
                "Fewer warning signs were detected in the supplied information. "
                "This does not confirm that the company is genuine."
            )

        # SAVE VERIFICATION REPORT

        verification = {
            "user_id": request.current_user["_id"],
            "company_name": company_name,
            "website": website,
            "email": email,
            "job_offer": job_offer,
            "prediction": prediction,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "warning_reasons": warning_reasons,
            "model_probabilities": probability_map,
            "model_risk_score": round(model_risk_score, 2),
            "created_at": datetime.now(timezone.utc)
        }

        result = company_verifications_collection.insert_one(
            verification
        )

        return jsonify({

            "message": message,

            "verification_id": str(result.inserted_id),

            "company_name": company_name,

            "prediction": prediction,

            "risk_level": risk_level,

            "risk_score": risk_score,

            "warning_reasons": warning_reasons,

            "model_probabilities": probability_map

        }), 200

    except Exception:

        app.logger.exception("Company verification error")

        return jsonify({
            "message": "Unable to verify company information. Please try again."
        }), 500


# ==========================================
# DASHBOARD STATISTICS
# ==========================================

@app.route("/api/dashboard/stats", methods=["GET"])
@token_required
def dashboard_stats():

    try:

        user_id = request.current_user["_id"]

        total = analyses_collection.count_documents({
            "user_id": user_id
        })

        low_risk = analyses_collection.count_documents({
            "user_id": user_id,
            "risk_level": "Low Risk"
        })

        medium_risk = analyses_collection.count_documents({
            "user_id": user_id,
            "risk_level": "Needs Verification"
        })

        high_risk = analyses_collection.count_documents({
            "user_id": user_id,
            "risk_level": "High Risk"
        })

        return jsonify({
            "total_analyzed": total,
            "low_risk": low_risk,
            "medium_risk": medium_risk,
            "high_risk": high_risk
        }), 200

    except Exception:

        app.logger.exception("Dashboard statistics error")

        return jsonify({
            "message": "Unable to load dashboard statistics"
        }), 500


# ==========================================
# GET USER ANALYSIS HISTORY
# ==========================================

@app.route("/api/history", methods=["GET"])
@token_required
def get_analysis_history():

    try:

        user_id = request.current_user["_id"]

        reports = analyses_collection.find(
            {"user_id": user_id}
        ).sort("created_at", -1)

        history = []

        for report in reports:

            history.append({

                "id": str(report["_id"]),

                "job_title": report.get("job_title", ""),

                "company_name": report.get("company_name", ""),

                "location": report.get("location", ""),

                "prediction": report.get("prediction", ""),

                "risk_level": report.get("risk_level", ""),

                "risk_score": report.get("risk_score", 0),

                "created_at": (
                    report["created_at"].isoformat()
                    if report.get("created_at")
                    else ""
                )

            })

        return jsonify({
            "message": "Analysis history retrieved successfully",
            "total": len(history),
            "history": history
        }), 200

    except Exception:

        app.logger.exception("History retrieval error")

        return jsonify({
            "message": "Unable to retrieve analysis history"
        }), 500


# ==========================================
# DELETE INDIVIDUAL HISTORY REPORT
# ==========================================

@app.route("/api/history/<analysis_id>", methods=["DELETE"])
@token_required
def delete_analysis_history(analysis_id):

    try:

        if not ObjectId.is_valid(analysis_id):

            return jsonify({
                "message": "Invalid analysis ID"
            }), 400

        result = analyses_collection.delete_one({

            "_id": ObjectId(analysis_id),

            "user_id": request.current_user["_id"]

        })

        if result.deleted_count == 0:

            return jsonify({
                "message": "Report not found or access denied"
            }), 404

        return jsonify({
            "message": "Analysis report deleted successfully"
        }), 200

    except Exception:

        app.logger.exception("History deletion error")

        return jsonify({
            "message": "Unable to delete analysis report"
        }), 500


# ==========================================
# UPDATE USER PROFILE
# ==========================================

@app.route("/api/auth/update-profile", methods=["PUT"])
@token_required
def update_profile():

    try:

        data = request.get_json(silent=True) or {}

        name = str(data.get("name", "")).strip()

        if not name:

            return jsonify({
                "message": "Name is required"
            }), 400

        users_collection.update_one(

            {"_id": request.current_user["_id"]},

            {"$set": {"name": name}}

        )

        return jsonify({

            "message": "Profile updated successfully",

            "user": {
                "name": name,
                "email": request.current_user["email"]
            }

        }), 200

    except Exception:

        app.logger.exception("Profile update error")

        return jsonify({
            "message": "Unable to update profile"
        }), 500


# ==========================================
# CHANGE PASSWORD
# ==========================================

@app.route("/api/auth/change-password", methods=["PUT"])
@token_required
def change_password():

    try:

        data = request.get_json(silent=True) or {}

        current_password = data.get("currentPassword", "")
        new_password = data.get("newPassword", "")
        confirm_password = data.get("confirmPassword", "")

        if not current_password or not new_password or not confirm_password:

            return jsonify({
                "message": "All password fields are required"
            }), 400

        if not check_password_hash(
            request.current_user["password"],
            current_password
        ):

            return jsonify({
                "message": "Current password is incorrect"
            }), 400

        if len(new_password) < 8:

            return jsonify({
                "message": "New password must contain at least 8 characters"
            }), 400

        if new_password != confirm_password:

            return jsonify({
                "message": "New passwords do not match"
            }), 400

        if current_password == new_password:

            return jsonify({
                "message": "New password must be different from current password"
            }), 400

        hashed_password = generate_password_hash(new_password)

        users_collection.update_one(

            {"_id": request.current_user["_id"]},

            {"$set": {"password": hashed_password}}

        )

        return jsonify({
            "message": "Password changed successfully. Please log in again."
        }), 200

    except Exception:

        app.logger.exception("Password change error")

        return jsonify({
            "message": "Unable to change password"
        }), 500


# ==========================================
# RUN FLASK SERVER
# ==========================================

if __name__ == "__main__":

    try:

        client.admin.command("ping")

        print("MongoDB Connected Successfully!")
        print("Database:", DATABASE_NAME)

    except Exception as error:

        print("MongoDB Connection Failed:", error)

    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", 5000)),
        debug=True
    )