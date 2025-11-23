from flask import Flask, request, render_template, redirect
from flask_sqlalchemy import SQLAlchemy
import string, random

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
db = SQLAlchemy(app)

class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(500), unique=True, nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)
    visits = db.Column(db.Integer, default=0)

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in chars[:length])

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        original = request.form['url']

        # 1) Aynı URL varsa yeniden üretme → Eski kodu getir
        existing = URL.query.filter_by(original_url=original).first()
        if existing:
            return render_template('index.html', short_code=existing.short_code)

        # 2) Yeni URL ise yeni kod üret
        code = generate_code()
        url = URL(original_url=original, short_code=code)
        db.session.add(url)
        db.session.commit()

        return render_template('index.html', short_code=code)

    return render_template('index.html')


@app.route('/list')
def list_urls():
    urls = URL.query.order_by(URL.id.desc()).all()
    return render_template('list.html', urls=urls)


@app.route('/<code>')
def go(code):
    url = URL.query.filter_by(short_code=code).first_or_404()
    url.visits += 1
    db.session.commit()
    return redirect(url.original_url)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
