import argparse

from django.core.validators import validate_email
from django.core.exceptions import ValidationError


def argparse_email_type(email_addr):
	'''	`argparse` validation method that can be used to parse/validate email address arguments from the CLI
	'''
	try:
		validate_email(email_addr)
		return email_addr

	except ValidationError as err:
		raise argparse.ArgumentTypeError('\n'.join(err.messages))

	except Exception as err:
		raise argparse.ArgumentTypeError(
			'Unable to parse email address, unspecified error occurred: %s' % err)
