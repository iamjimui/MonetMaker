"""
Class representing an image, with tracking of colorspace
"""
import os
import cv2
import json

LAYER_TYPE_GRAYSCALE = "GRAYSCALE"
LAYER_TYPE_BLURRED = "BLURRED"
LAYER_TYPE_CANNY = "CANNY"
LAYER_TYPE_COLOR = "COLOR"

class Image:
	"""
	Class representing an image, with tracking of colorspaccec
	"""
	def __init__(self, image_path, colorspace = cv2.IMREAD_UNCHANGED) -> None:
		self.image_path = image_path
		self.image_data = cv2.imread(image_path, colorspace)
		self.original_image_data = self.image_data.copy()

		if self.image_data is None:
			raise IOError("Image could not be loaded")

		# Get the dimensions of the image
		self.height, self.width, self.depth = self.image_data.shape

		if self.depth == 4:
			self.image_data = self.convert(cv2.COLOR_BGRA2BGR)
			self.depth = 3

		self.detect_colorspace()

		# Layers system for colored rendering
		self.layers = []

	def get_size(self):
		"""
		Get the size of the image in pixels (Width, Height)
		"""
		return (self.width, self.height)

	def get_dimensions(self):
		"""
		Get the dimensions of the image in pixels (Width, Height, Depth)
		"""
		return (self.width, self.height, self.depth)

	def get_height(self):
		"""
		Get the height of the image in pixels
		"""
		return self.height

	def get_width(self):
		"""
		Get the width of the image in pixels
		"""
		return self.width

	def detect_colorspace(self):
		"""
		Detect the colorspace of the image from the depth
		We just want to know how many channels the image has
		"""
		if self.depth == 4:
			self.color = "BGRA"
		elif self.depth == 3:
			self.color = "BGR"
		elif self.depth == 1:
			self.color = "GRAYSCALE"

	def is_loaded(self):
		"""
		Checks if the image is properly loaded
		"""
		return self.image_data is not None

	def convert(self, colorspace):
		"""
		Convert the image to another colorspace
		We don't convert in-place to keep the original data intact
		"""
		return cv2.cvtColor(self.image_data, colorspace)

	def get_grayscale(self):
		"""
		Convert the image to grayscale
		"""
		if self.color == "GRAYSCALE":
			return self.image_data.copy()

		return self.convert(cv2.COLOR_BGR2GRAY)

	def to_grayscale(self):
		"""
		Convert the image to grayscale in-place
		"""
		self.image_data = self.get_grayscale()
		self.depth = 1
		self.detect_colorspace()

	def save(self, path):
		"""
		Writes the image to disk
		"""
		cv2.imwrite(path, self.image_data)

	def get_data(self):
		"""
		Get the pixel data of the image
		"""
		return self.image_data.copy()

	def get_original_data(self):
		"""
		Get the original pixel data of the image
		"""
		return self.original_image_data.copy()

	def get_color(self):
		"""
		Get the current colorspace of the image
		"""
		return self.color

	def restore(self):
		"""
		Restores the image to its original state
		"""
		self.image_data = self.original_image_data.copy()
		self.height, self.width, self.depth = self.image_data.shape
		self.detect_colorspace()

	def get_pixel(self, width, height):
		"""
		Get the pixel at the specified coordinates
		"""
		return self.image_data[height, width]

	# Can't type image as Image because of circular import
	# Python do be really stupid sometimes
	# C++ > all
	def copy(self, image):
		"""
		Copies the data from another image
		"""
		self.image_data = image.get_data()
		self.detect_colorspace()

	def iterator(self):
		"""
		Returns an iterator for the image
		"""
		return PixelIterator(self)

	def set_data(self, data):
		"""
		Sets the pixel data of the image
		"""
		self.image_data = data
		self.detect_colorspace()

	def get_layers(self):
		"""
		Get image layers
		"""
		return self.layers

	def add_layer(self, name, layer):
		"""
		Add a render layer
		"""
		self.layers.append(tuple([name, layer]))
		#Dump the layer array to disk as json
		# with open(f"{self.image_path}_{name}.json", "w") as f:
		# 	json.dump(layer.tolist(), f, indent=4)


	def add_layers(self, layers):
		"""
		Add multiple layers
		"""
		self.layers.extend(layers)

	def get_layer(self, name):
		"""
		Get a specific layer by name
		"""
		for layer in self.layers:
			if layer[0] == name:
				return layer

		return None

	def get_top_layer(self):
		"""
		Get the top layer
		"""
		if len(self.layers) == 0:
			return tuple(["ORIGINAL", self.get_data()])

		return self.layers[-1]

	def reset_layers(self):
		"""
		Remove all layers
		"""
		self.layers = []

	def reload_images(self):
		"""
		Saves the layers on disk and reloads them
		"""
		new_layers = []

		for layer in self.layers:
			cv2.imwrite(f"{self.image_path}_{layer[0]}.png", layer[1])
			new_image_data = cv2.imread(f"{self.image_path}_{layer[0]}.png")
			os.remove(f"{self.image_path}_{layer[0]}.png")
			new_layers.append(tuple([layer[0], new_image_data]))

		self.layers = new_layers

		print("Images reloaded")

class PixelIterator:
	"""
	Iterator for an image, going over every pixel
	"""
	def __init__(self, image: Image) -> None:
		self.image = image
		self.curr_width = 0
		self.curr_height = 0

	def __iter__(self):
		return self

	def __next__(self):
		"""
		Returns both the coordinates and the pixel value
		Pixel value can be either a single value (grayscale) or a tuple of three values (BGR)
		"""
		# Stop if we reach the end of the image
		if self.curr_height == self.image.height:
			raise StopIteration

		pixel = self.image.get_pixel(self.curr_width, self.curr_height)

		self.curr_width += 1

		if self.curr_width == self.image.get_width():
			self.curr_width = 0
			self.curr_height += 1

		return ((self.curr_width, self.curr_height), pixel)

	def reset(self):
		"""
		Resets the iterator
		"""
		self.curr_width = 0
		self.curr_height = 0

class LayerIterator:
	"""
	Iterator for an image, going over every pixel
	"""
	def __init__(self, image: cv2.typing.MatLike) -> None:
		self.image = image
		self.curr_width = 0
		self.curr_height = 0

	def __iter__(self):
		return self

	def __next__(self):
		"""
		Returns both the coordinates and the pixel value
		Pixel value can be either a single value (grayscale) or a tuple of three values (BGR)
		"""
		# Stop if we reach the end of the image
		if self.curr_height == self.image.shape[1]:
			raise StopIteration

		pixel = self.image[self.curr_width, self.curr_height]

		self.curr_width += 1

		if self.curr_width == self.image.get_width():
			self.curr_width = 0
			self.curr_height += 1

		return ((self.curr_width, self.curr_height), pixel)

	def reset(self):
		"""
		Resets the iterator
		"""
		self.curr_width = 0
		self.curr_height = 0
