from flask import Blueprint, render_template
from routes import login_required

community_bp = Blueprint("community", __name__, url_prefix="/community")


@community_bp.route("/")
@login_required
def index():
    return render_template("coming_soon.html", title="Community Hub", phase="Phase 5")
