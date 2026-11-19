import os

from antibody.action.connection.connect import connect_with_token
from antibody.action.service.app import create_app
from antibody.sources.grouping.embed import FastEmbedEmbedder

app = create_app(FastEmbedEmbedder(), connect_with_token, os.environ)
