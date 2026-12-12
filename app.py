from flask import Flask, request, render_template_string, redirect, session
import boto3

app = Flask(__name__)
app.secret_key = 'secret123'

# AWS S3
s3 = boto3.client('s3')
bucket_name = 'student-image-gallery-demo'

# 🔐 Your Credentials
USERNAME = "admin" 
PASSWORD = "admin123" 

# 🔹 Login Page
login_html = """
<!DOCTYPE html>
<html>
<head>
<title>Login</title>
<style>
body {
    font-family: Arial;
    background: linear-gradient(to right, #667eea, #764ba2);
    text-align: center;
    color: white;
}
.login-box {
    background: white;
    color: black;
    padding: 30px;
    margin-top: 100px;
    display: inline-block;
    border-radius: 10px;
}
input {
    margin: 10px;
    padding: 10px;
}
button {
    padding: 10px 20px;
    background: #667eea;
    color: white;
    border: none;
}
</style>
</head>
<body>

<div class="login-box">
<h2>🔒 Login</h2>
<form method="POST">
<input type="text" name="username" placeholder="Username" required><br>
<input type="password" name="password" placeholder="Password" required><br>
<button type="submit">Login</button>
</form>
</div>

</body>
</html>
"""

# 🔹 Main App UI
html = """
<!DOCTYPE html>
<html>
<head>
<title>Image Upload App</title>
<style>
body {
    font-family: Arial;
    background: linear-gradient(to right, #74ebd5, #ACB6E5);
    text-align: center;
}
.container {
    background: white;
    padding: 20px;
    margin: 50px auto;
    width: 60%;
    border-radius: 10px;
}
img {
    margin: 10px;
    border-radius: 10px;
}
button {
    padding: 10px 20px;
    background: green;
    color: white;
    border: none;
}
</style>
</head>
<body>

<div class="container">
<h1>📸 Secure Image Upload App</h1>

<form method="POST" action="/upload" enctype="multipart/form-data">
<input type="file" name="file" required>
<br><br>
<button type="submit">Upload</button>
</form>

<h2>Uploaded Images</h2>

{% for img in images %}
<img src="{{img}}" width="200">
{% endfor %}

<br><br>
<a href="/logout">Logout</a>

</div>

</body>
</html>
"""

# 🔹 Login Route
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == USERNAME and request.form['password'] == PASSWORD:
            session['logged_in'] = True
            return redirect('/home')
        else:
            return "Invalid Credentials ❌"
    return render_template_string(login_html)

# 🔹 Home (Protected)
@app.route('/home')
def home():
    if not session.get('logged_in'):
        return redirect('/')

    objects = s3.list_objects_v2(Bucket=bucket_name)

    images = []
    if 'Contents' in objects:
        for obj in objects['Contents']:
            url = f"https://{bucket_name}.s3.amazonaws.com/{obj['Key']}"
            images.append(url)

    return render_template_string(html, images=images)

# 🔹 Upload
@app.route('/upload', methods=['POST'])
def upload():
    if not session.get('logged_in'):
        return redirect('/')

    file = request.files['file']
    s3.upload_fileobj(file, bucket_name, file.filename)
    return redirect('/home')

# 🔹 Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)