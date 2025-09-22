
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(10))
    has_voted = db.Column(db.Boolean, default=False)

class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    party = db.Column(db.String(100))
    votes = db.Column(db.Integer, default=0)

@app.before_first_request
def create_tables():
    db.create_all()
    if Candidate.query.count() == 0:
        candidates = [
            Candidate(name='Geeth', party='TRS'),
            Candidate(name='Nandu', party='YSRCP'),
            Candidate(name='Deepak', party='Congress'),
            Candidate(name='Vinay', party='TDP'),
            Candidate(name='Harsha', party='BJP')
        ]
        db.session.add_all(candidates)
        db.session.commit()


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('register.html', error="Email already registered.")
        user = User(name=name, email=email, password=password, role=role)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user_id'] = user.id
            session['role'] = user.role
            if user.role == 'admin':
                return redirect(url_for('admin'))
            elif user.role == 'user':
                return redirect(url_for('user'))
            elif user.role == 'candidate':
                return redirect(url_for('candidate'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/admin')
def admin():
    if 'role' in session and session['role'] == 'admin':
        users = User.query.all()
        candidates = Candidate.query.all()
        return render_template('admin.html', users=users, candidates=candidates)
    return redirect(url_for('login'))

@app.route('/user', methods=['GET', 'POST'])
def user():
    if 'role' in session and session['role'] == 'user':
        current_user = User.query.get(session.get('user_id'))
        if not current_user:
            return redirect(url_for('login'))
        candidates = Candidate.query.all()
        if request.method == 'POST' and not current_user.has_voted:
            candidate_id = request.form.get('candidate')
            if not candidate_id:
                return "No candidate selected", 400
            candidate = Candidate.query.get(candidate_id)
            if candidate:
                candidate.votes += 1
                current_user.has_voted = True
                db.session.commit()
                return render_template('user.html', candidates=candidates, has_voted=True, success=True)
        return render_template('user.html', candidates=candidates, has_voted=current_user.has_voted)
    return redirect(url_for('login'))

@app.route('/candidate')
def candidate():
    if 'role' in session and session['role'] == 'candidate':
        all_candidates = Candidate.query.all()
        return render_template('candidate.html', candidates=all_candidates)
    return redirect(url_for('login'))


@app.route('/results')
def results():
    if 'role' in session and session['role'] != 'admin':
        return redirect(url_for('login'))

    candidates = Candidate.query.all()
    if not candidates:
        highest_votes = 0
    else:
        highest_votes = max(c.votes for c in candidates)
    
    return render_template('results.html', candidates=candidates, highest_votes=highest_votes)


if __name__ == '__main__':
    app.run(debug=True)
    

