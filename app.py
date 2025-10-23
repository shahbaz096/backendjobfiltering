from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
from sqlalchemy import desc, asc

app = Flask(__name__)
CORS(app)

# Use local SQLite for development
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jobs.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -----------------------------
# Database Model
# -----------------------------
class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    posting_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    job_type = db.Column(db.String(100))
    tags = db.Column(db.String(1000))  # comma-separated tags

    def tags_list(self):
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "posting_date": self.posting_date.isoformat(),
            "job_type": self.job_type,
            "tags": self.tags_list()
        }

# -----------------------------
# Initialize Database
# -----------------------------
with app.app_context():
    db.create_all()

# -----------------------------
# Routes
# -----------------------------
@app.route('/')
def home():
    return "Hello from backend!"

# Create Job
@app.route('/jobs', methods=['POST'])
def create_job():
    data = request.get_json() or {}
    missing = [f for f in ('title', 'company', 'location') if not data.get(f) or not str(data.get(f)).strip()]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    tags_in = data.get('tags')
    if isinstance(tags_in, list):
        tags_str = ','.join([t.strip() for t in tags_in if t and str(t).strip()])
    else:
        tags_str = str(tags_in or '')

    job = Job(
        title=str(data['title']).strip(),
        company=str(data['company']).strip(),
        location=str(data['location']).strip(),
        posting_date=datetime.fromisoformat(data['posting_date']) if data.get('posting_date') else datetime.utcnow(),
        job_type=str(data.get('job_type') or '').strip(),
        tags=tags_str
    )
    db.session.add(job)
    db.session.commit()
    return jsonify(job.to_dict()), 201

# List / Filter / Sort Jobs
@app.route('/jobs', methods=['GET'])
def list_jobs():
    job_type = request.args.get('job_type')
    location = request.args.get('location')
    tag = request.args.get('tag')
    q = request.args.get('q')
    sort = request.args.get('sort')

    query = Job.query

    if job_type:
        query = query.filter(Job.job_type.ilike(f"%{job_type}%"))
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    if tag:
        query = query.filter(Job.tags.ilike(f"%{tag}%"))
    if q:
        query = query.filter((Job.title.ilike(f"%{q}%")) | (Job.company.ilike(f"%{q}%")))

    # Sorting
    if sort == 'posting_date_asc':
        query = query.order_by(asc(Job.posting_date))
    else:
        query = query.order_by(desc(Job.posting_date))

    jobs = query.all()
    return jsonify([j.to_dict() for j in jobs])

# Get Single Job
@app.route('/jobs/<int:job_id>', methods=['GET'])
def get_job(job_id):
    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    return jsonify(job.to_dict())

# Update Job
@app.route('/jobs/<int:job_id>', methods=['PUT', 'PATCH'])
def update_job(job_id):
    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    data = request.get_json() or {}

    for field in ['title', 'company', 'location', 'job_type', 'tags']:
        if field in data:
            value = str(data[field]).strip() if data[field] else ''
            if field in ['title', 'company', 'location'] and not value:
                return jsonify({"error": f"{field} must not be empty"}), 400
            if field == 'tags' and isinstance(data[field], list):
                value = ','.join([t.strip() for t in data[field] if t.strip()])
            setattr(job, field, value)

    db.session.commit()
    return jsonify(job.to_dict())

# Delete Job
@app.route('/jobs/<int:job_id>', methods=['DELETE'])
def delete_job(job_id):
    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    db.session.delete(job)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200

# -----------------------------
# Run Server
# -----------------------------
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
