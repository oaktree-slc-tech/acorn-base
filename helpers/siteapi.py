from .. import auth as guru_auth
from .base import gsetting


def guruapi_site_credentials():
	''' Return the site API crednetials defined in GURU_SITE_ID and GURU_SITE_SECRET_KEy
	'''
	return gsetting('GURU_SITE_ID'), gsetting('GURU_SITE_SECRET_KEY')


def guruapi_data_signature(accessid, secretkey, data):
	'''	Create a secure signature for the provided data
		@input accessid (str): Access ID for which the signature should be created
		@input secretkey (str): Secret key to be used for signing the signature
		@input data (dict): Dictionary of data to be signed
	'''
	return guru_auth.create_signature(accessid, secretkey, data, sigdata_only=True)