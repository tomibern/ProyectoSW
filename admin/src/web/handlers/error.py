from dataclasses import dataclass
from flask import render_template

def not_found(o):
    return render_template('404.html'), 404