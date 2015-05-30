import hmac, hashlib, logging

from ..errors import OperationError


SUPPORTED_DIGEST_METHODS = ('hex',)


def hmac_signature(secret_key, sig_string, sigmethod=hashlib.sha1, digestmethod='hex'):
	'''	Create an hmac signature of the data in sig_string
		
		@input secret_key (str): Signing key
		@input sig_string (str): String to be signed
		@input sigmethod (default=hashlib.sha1): Method which should be used to generate the signature
		@input digestmethod (str, default='hex'): Method which should be used to encode the signature digest

		@returns encoded version of signature
	'''
	sig = hmac.new(secret_key, sig_string, sigmethod)
	if not digestmethod	in SUPPORTED_DIGEST_METHODS:
		raise OperationError('Unable to generate signature digest, %s not supported. Supported methods: '
			% (str(digestmethod), ', '.join(SUPPORTED_DIGEST_METHODS)))
	return sig.hexdigest() if digestmethod == 'hex' else None