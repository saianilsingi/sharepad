from flask import Flask, request, redirect, make_response, render_template_string
import os

app = Flask(__name__)

SHARED_SECRET = os.environ.get("NOTEPAD_SECRET", "Roomies101")
NOTE_FILE = "notes.txt"
COOKIE_NAME = "notepad_secret"

# HTML Templates (inline for simplicity)
login_template = """
<html>
    <head><title>Login</title></head>
    <body>
        <h2>Enter Shared Secret</h2>
        <form method="post" action="/login">
            <input type="password" name="secret" />
            <button type="submit">Login</button>
        </form>
    </body>
</html>
"""

notepad_template = """
<html>
    <head><title>Shared Notepad</title></head>
    <body>
        <h2>Shared Notepad</h2>
        <form method="post" action="/save">
            <textarea name="content" rows="20" cols="80">{{ content }}</textarea><br/>
            <button type="submit">Save</button>
            <input type="file" accept="image/*" id="imageInput"/> <br><br>
            <img id="preview" style="display:none; max-width: 300px;" />
        </form>
        <p><a href="/logout">Logout</a></p>

        <script>
    const input = document.getElementById('imageInput');
    const preview = document.getElementById('preview');

    input.addEventListener('change', function () {
      const file = this.files[0];

      if (file) {
        const reader = new FileReader();

        reader.onload = function (e) {
          preview.src = e.target.result;
          preview.style.display = 'block';
        };

        reader.readAsDataURL(file); // Convert file to base64 string
      }
    });
  </script>

    </body>
</html>
"""

def is_authenticated():
    return request.cookies.get(COOKIE_NAME) == SHARED_SECRET

@app.route("/")
def home():
    if not is_authenticated():
        return redirect("/login")
    try:
        with open(NOTE_FILE, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        content = ""
    return render_template_string(notepad_template, content=content)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        secret = request.form.get("secret")
        if secret == SHARED_SECRET:
            resp = make_response(redirect("/"))
            resp.set_cookie(COOKIE_NAME, secret, httponly=True)
            return resp
        else:
            return "<h3>Incorrect secret. <a href='/login'>Try again</a></h3>", 403
    return login_template

@app.route("/save", methods=["POST"])
def save():
    if not is_authenticated():
        return "Forbidden", 403
    content = request.form.get("content", "")
    with open(NOTE_FILE, "w", encoding="utf-8") as f:
        f.write(content)
    return redirect("/")

@app.route("/logout")
def logout():
    resp = make_response(redirect("/login"))
    resp.delete_cookie(COOKIE_NAME)
    return resp

if __name__ == "__main__":
    # Only runs if executing locally, not on PythonAnywhere
    app.run(debug=True)
