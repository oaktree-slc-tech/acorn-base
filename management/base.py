from __future__ import absolute_import
import six
import logging as python_logging

from django.core.management.base import BaseCommand

from ..helpers import gsetting
from ..helpers.utils.logs import LOGGING_LEVELS
from .. import apisettings as gapicodes
from ..errors import ConfigurationError
from ..serverconfig.base import logger as basecommand_logger

from .logging import init_management_logging

logger = python_logging.getLogger(__name__)


class GuruBaseManagementCommand(BaseCommand):
	'''	Base Guru Labs management which provides helper methods for setting the logging
		configuration for the command and managing ouput
	'''
	loglevel = gapicodes.MANAGEMENT_LOG_LEVEL
	logformat = gapicodes.MANAGEMENT_LOG_FORMAT

	def initManagementLoggingConfiguration(self, clargs=None, options=None, apply=True):
		'''	Configure the logging options for the management command
		'''
		clargs = clargs or tuple()
		cloptions = options or {}

		# Set verbosity level from the command line options
		if options.get('verbosity') is not None:			

			if options.get('verbosity') == 0: loglevel = 'critical'
			elif options.get('verbosity') == 1: loglevel = 'error'
			elif options.get('verbosity') == 2: loglevel = 'info'
			else: loglevel = 'debug'

		# Set verbosity level from configuration
		else: loglevel = gsetting('LOG_LEVEL_CONSOLE') or gapicodes.MANAGEMENT_LOG_LEVEL

		self.loglevel = loglevel

		# Apply the logging configuration to the base command logger and to the managmeent command logger
		self.applyManagementLoggingConfiguration(command_logger=basecommand_logger)
		self.applyManagementLoggingConfiguration()

	def applyManagementLoggingConfiguration(self, command_logger=logger):
		'''	Apply the logging configuration to the provided command logger, ensure that a logging
			handler is associated with the logger to manage output.
		'''
		# Ensure that the loglevel is valid
		if not self.loglevel.lower() in six.iterkeys(LOGGING_LEVELS):
			raise ConfigurationError('Invalid log level: %r. Supported logging levels: %s'
				% (self.loglevel, ', '.join(six.iterkeys(LOGGING_LEVELS))))

		# Create console handler set to the log level of the base command and add to loggers which
		# have not had a handler associated with them
		console_handler = python_logging.StreamHandler()
		console_handler.setLevel(LOGGING_LEVELS.get(self.loglevel.lower()))
		if not len(command_logger.handlers):
			command_logger.addHandler(console_handler)

		logger.debug('Apply management logging configuration to %s: level=%s.' 
			% (command_logger.name, self.loglevel))
		command_logger.setLevel(LOGGING_LEVELS.get(self.loglevel.lower()))
