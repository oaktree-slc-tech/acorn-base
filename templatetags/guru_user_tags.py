from ..helpers.user import user_displayname

from .base import register


@register.filter
def template_user_displayname(user):
	'''	Template tag which will assemble a display name/label for the provided user.
	'''
	return user_displayname(user)

