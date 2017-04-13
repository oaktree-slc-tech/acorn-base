from six.moves import html_parser
from .base import register


@register.filter
def html_unescape(val, *args, **kwargs):
	'''	Return an unescaped HTML input string
	'''
	parser = html_parser.HTMLParser()
	return parser.unescape(val)
	