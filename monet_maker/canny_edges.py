"""
Canny edges functions
"""

import cv2
import numpy

from .image import Image

def get_image_edges_data(image: Image):
	"""
	Returns the edges generated from Canny edge detection
	Uses a hysteriasis parameter that defos should be a slider
	"""
	work_layer = image.get_top_layer()
	image_data = work_layer[1].copy()

	# Get the median value of the grayscale pixels
	pixel_median = numpy.median(image_data)

	# Calculate the lower and upper thresholds for the Canny edge detector
	# see https://stackoverflow.com/questions/25125670/best-value-for-threshold-in-canny
	# We can't use a slider for this step, so we'll just make it 0.33
	# For next time, maybe put the hysteriasis parameter in the function params so we can change it
	hysteriasis = 1/3
	lower_threshold = int(max(0, (1.0 - hysteriasis) * pixel_median))
	upper_threshold = int(min(255, (1.0 + hysteriasis) * pixel_median))

	# Apply the Canny edge detector
	edged = cv2.Canny(image_data, lower_threshold, upper_threshold)

	return edged

def add_blur_layer(image: Image, kernel_size: int = 5, blur_type: str = "gaussian"):
	"""
	Applies a blur to the image
	Modifies the image in_place
	"""
	work_layer = image.get_top_layer()
	image_data = work_layer[1].copy()

	if blur_type == "gaussian":
		blurred_image = cv2.GaussianBlur(image_data, (kernel_size, kernel_size), 0)
	elif blur_type == "median":
		blurred_image = cv2.medianBlur(image_data, kernel_size)
	elif blur_type == "box":
		blurred_image = cv2.blur(image_data, (kernel_size, kernel_size))
	elif blur_type == "nbox":
		# The kernel size must be an odd number
		if kernel_size % 2 == 0:
			raise ValueError("The kernel size must be an odd number")
		blurred_image = cv2.boxFilter(image_data, -1, (kernel_size, kernel_size))
	elif blur_type == "bilateral":
		blurred_image = cv2.bilateralFilter(image_data, kernel_size, 75, 75)
	else:
		raise ValueError("Invalid blur type")

	image.add_layer("BLURRED", blurred_image)

	return blurred_image

def add_canny_edges_layer(image: Image):
	"""
	Generates the Canny edges of an image
	Modifies the image in-place
	"""
	# Turn the image into grayscale
	grayscaled_image = image.get_grayscale()

	image.add_layer("GRAYSCALE", grayscaled_image)

	# Generate the Canny edges using the grayscaled version
	image_edges = get_image_edges_data(image)

	# Tricky part here
	# The Canny edges are white on black, but we want black on white
	# Using bitwise_not, we inverse the colors
	# see https://docs.opencv.org/4.x/d0/d86/tutorial_py_image_arithmetics.html
	inverted_image_canny = cv2.bitwise_not(image_edges)

	image.add_layer("CANNY", inverted_image_canny)

	return inverted_image_canny
