"""
Module to render an image in a GUI
"""
import cv2
from monet_maker.image import Image
from monet_maker.renderers.turtle_render import turtle_anim_render
from monet_maker.renderers.pygame_render import (
	pygame_anim_render,
	pygame_anim_nns_render,
	pygame_nns_layered_render
)
from monet_maker.clustering import partition_image_by_colors

def show_image(image_data):
	"""
	Displays the image
	"""
	cv2.imshow("Monet Maker", image_data)
	cv2.waitKey()

def image_compare(image_1: Image, image_2: Image):
	"""
	Compares the image data to the original image
	"""
	if image_1.get_size() != image_2.get_size():
		raise ValueError("The images must have the same size")

	first_image = image_1.get_data()
	second_image = image_2.get_grayscale()

	# Merge the two images together
	# see https://answers.opencv.org/question/175912/how-to-display-multiple-images-in-one-window/
	merged_image = cv2.hconcat([first_image, second_image])

	cv2.imshow("Comparison", merged_image)
	cv2.waitKey()

def turtle_render(image: Image, speed: int):
	"""
	Displays the image with a line by line animation using turtle
	"""
	turtle_anim_render(image, speed)

def pygame_render(image: Image,
				  speed: int,
				  nns: bool,
				  layered: bool = False,
				  max_layers_count = 25):
	"""
	Displays the image with a line by line animation using pygame
	"""
	if nns and layered:
		pygame_nns_layered_render(image, speed)
	elif nns:
		pygame_anim_nns_render(image, speed)
	else:
		pygame_anim_render(image, speed)

def render_image(**kwargs):
	"""
	Renders the image
	Accepted arguments are:
	- image: The image to render
	- speed: The speed at which the image is displayed
	- renderer: The rendering engine to use
	- render_mode: The rendering mode to use, either linear or nns (Nearest Neighbour Search)
	- target_layer: The target layer to render. All previous layers will be rendered as well
	"""

	if kwargs["renderer"] == "turtle":
		turtle_render(kwargs["image"], kwargs["speed"])

	elif kwargs["renderer"] == "pygame":
		pygame_render(kwargs["image"],
					  kwargs["speed"],
					  (kwargs["render_mode"] == "nns"),
					  (kwargs["target_layer"] == 'color'),
					  kwargs["layers_count"])

	else:
		raise ValueError("Invalid rendering engine")
