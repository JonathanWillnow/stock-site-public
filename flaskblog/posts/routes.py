from flask import render_template, Blueprint

posts = Blueprint('posts', __name__)

# Routes for blogposts

@posts.route("/post/metrics_explained", methods=['GET', 'POST'])
def get_metrics_explained():
    return render_template('blogposts/blogpost_metrics_explained.html', title="Metrics Explained" )

@posts.route("/post/FamaFrenchModel", methods=['GET', 'POST'])
def get_FamaFrenchModel():
    return render_template('blogposts/blogpost_FamaFrench_Intro.html', title="Fama French Model ")


