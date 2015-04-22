from django.core.files.base import ContentFile


class StreamFile(ContentFile):
	'''	Django file wrapper suitable for file-like objects (e.g., StingIO)
	'''
	def __init__(self, stream):
		super(ContentFile, self).__init__(stream)
		stream.seek(0, 2)
		self.size = stream.tell()