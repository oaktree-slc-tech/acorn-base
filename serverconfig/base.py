import logging

logger = logging.getLogger(__name__)


class ServerConfigBaseOperation(object):
	'''	Base class used for running Guru Labs server configuration operations
	'''

	def __init__(self, clargs=None, options=None, log=True):
		'''	Initialize the operation manager class
			@input clargs (default=None): Arguments for the database init manager
			@input options (default=None): Options for the database init manager
		'''
		self.clargs = clargs or []
		self.options = options or {}
		self.logoutput = log

	def log(self, msg, priority='info', command_logger=logger):
		if self.logoutput: getattr(command_logger, priority.lower())(msg)