"""
Main program entry point
"""

import os
import argparse
import cv2

from monet_maker.canny_edges import add_canny_edges_layer, add_blur_layer
from monet_maker.clustering import add_color_layers
from monet_maker.image_render import (
	render_image
)
from monet_maker.image import Image

def save_image(image: Image, image_path: str):
	"""
	Saves the image data to a file
	"""

	for layer in image.get_layers():
		output_path = f"{os.getcwd()}/output/{os.path.basename(image_path).split('.')[0]}_{layer[0]}.png"
		cv2.imwrite(output_path, layer[1])

		print(f"Image has been saved at {output_path}")

def check_arguments_validity(args):
	"""
	Checks if the arguments are coherent and valid
	"""
	if not os.path.exists(args.image):
		raise ValueError(f"The specified image path {args.image} does not exist")

	if args.blur and args.blur_kernel_size % 2 == 0:
		raise ValueError("The blur kernel size must be an odd number")

	if args.blur_type not in ["gaussian", "median", "box", "nbox", "bilateral"]:
		raise ValueError("Invalid blur type")

def setup_arguments():
	"""
	Sets up the command line arguments
	"""
	parser = argparse.ArgumentParser(
		prog="MonetMaker",
		description="Generates a canvas from an existing image"
	)

	parser.add_argument("-i",
					 "--image",
					 type=str,
					 required=True,
					 help="Path to an image file")

	parser.add_argument("-b",
					 "--blur",
					 action="store_true",
					 default=False,
					 help="Apply a blur to the image, default is false")

	parser.add_argument("-bk",
					 "--blur-kernel-size",
					 type=int,
					 default=3,
					 help="Kernel size for the blur (must be an odd number), default is 3")

	parser.add_argument("-bt",
					 "--blur-type",
					 type=str,
					 default="gaussian",
					 choices=["gaussian", "median", "box", "nbox", "bilateral"],
					 help="Type of blur to apply, default is gaussian")

	parser.add_argument("-s",
					 "--speed",
					 type=int,
					 default=50,
					 help="Speed at which the image is displayed, default is 50")

	parser.add_argument("-re",
					 "--renderer",
					 type=str,
					 default="pygame",
					 choices=["turtle", "pygame"],
					 help="Rendering engine to use for final image display, default is pygame")

	parser.add_argument("-rm",
					 "--render-mode",
					 type=str,
					 default="nns",
					 choices=["linear", "nns"],
					 help="Rendering mode to use for final image display, default is nns (Near Neighbour Search)")

	parser.add_argument("-lc",
					 "--layers-count",
					 type=int,
					 default=5,
					 help="Number of color layers to partition the image into, default is 5")

	parser.add_argument("-tl",
					 "--target-layer",
					 type=str,
					 default="color",
					 choices=["edges", "color"],
					 help="The target layer to render, default is color")

	args = parser.parse_args()

	check_arguments_validity(args)

	return args

def main():
	"""
	Program entry point
	"""
	args = setup_arguments()

	image = Image(args.image)

	# Blur the image is asked
	if args.blur:
		add_blur_layer(image, args.blur_kernel_size, args.blur_type)

	# Extracct the edges
	add_canny_edges_layer(image)

	# Extract the color layers
	add_color_layers(image, args.layers_count)

	save_image(image, args.image)

	render_image(image=image,
			  speed=args.speed,
			  renderer=args.renderer,
			  render_mode=args.render_mode,
			  target_layer=args.target_layer,
			  layers_count=args.layers_count)

if __name__ == "__main__":
	main()
