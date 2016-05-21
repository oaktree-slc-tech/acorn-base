from __future__ import absolute_import
import logging as python_logging

from django.core.management.base import BaseCommand

from ..helpers import gsetting
from .. import apisettings as gapicodes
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
		if options.get('verbosity'):
			if options.get('verbosity') == 0: loglevel = 'error'
			elif options.get('verbosity') == 1: loglevel = 'info'
			else: loglevel = 'debug'

		# Set verbosity level from configuration
		else: loglevel = gsetting('LOG_LEVEL_CONSOLE') or gapicodes.MANAGEMENT_LOG_LEVEL

		self.loglevel = loglevel

		# Apply the logging configuration to the base command logger and to the managmeent command logger
		self.applyManagemntLoggingConfiguration(command_logger=basecommand_logger)
		self.applyManagemntLoggingConfiguration()

	def applyManagemntLoggingConfiguration(self, command_logger=logger):
		'''	Apply the logging configuration to the provided command logger
		'''
		logger.debug('Apply management logging configuration to %s: level=%s.' 
			% (command_logger.name, self.loglevel))
		if self.loglevel.lower() == 'debug':
			command_logger.setLevel(python_logging.DEBUG)
		elif self.loglevel.lower() == 'info':
			command_logger.setLevel(python_logging.INFO)
		elif self.loglevel.lower() == 'error':
			command_logger.setLevel(python_logging.ERROR)
		elif self.loglevel.lower() == 'critical':
			command_logger.setLevel(python_logging.CRITICAL)