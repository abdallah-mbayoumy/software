from flask import Blueprint, render_template
from routes import login_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@login_required
def index():
    return render_template("coming_soon.html", title="Admin Moderation & Catalogs", phase="Phase 5")
