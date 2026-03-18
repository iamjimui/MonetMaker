"""
Set of rendering functions made for Pygame
"""

import turtle
from monet_maker.image import Image

def setup_turtle(width: int, height: int, speed: int = 250):
	turtle.speed(speed)
	turtle.hideturtle()
	turtle.bgcolor("white")

	# Screen setup
	screen = turtle.Screen()
	screen.setup(width, height)
	# Disable automatic animation, we will do it manually
	screen.tracer(0)

	# Pen setup
	# Hide the turtle because we're obviously not drawing geometry
	pen = turtle.Turtle(visible=False)
	pen.hideturtle()
	pen.penup()
	converted_coordinates = convert_coordinates(width, height, 0, 0)
	pen.teleport(converted_coordinates[0], converted_coordinates[1])
	print(pen.position())

	return (screen, pen)

def convert_coordinates(image_width: int, image_height: int, width: int, height: int):
	"""
	Converts the pixel coordinates to Turtle coordinates
	The origin is at the center of the screen
	"""
	adjusted_height = int((image_height / 2) - height)
	adjusted_width = int((image_width / -2) + width)

	return (adjusted_width, adjusted_height)

def turtle_anim_render(image: Image, speed: int = 250):
	"""
	Displays the image with a line by line animation using turtle
	"""
	# Get the image dimensions
	image_width, image_height = image.get_size()

	# Set up the turtle
	screen, pen = setup_turtle(image_width, image_height, speed)

	drawn_pixels_count = 0

	# Get an iterator on the image
	pixels_iterator = image.iterator()

	for pixel in pixels_iterator:
		coordinates, value = pixel
		pixel_width, pixel_height = coordinates

		# If the turtle reaches the end of the line, it goes to the next line
		if pixel_width == image_width - 1:
			pen.penup()
			converted_coordinates = convert_coordinates(image_width, image_height, 0, pixel_height)
			pen.teleport(converted_coordinates[0], converted_coordinates[1])

		if value <= 127:
			pen.pendown()
			pen.forward(1)
			drawn_pixels_count += 1
			if drawn_pixels_count == speed:
				turtle.update()
				drawn_pixels_count = 0
		else:
			pen.penup()
			pen.forward(1)

	print("done")
	turtle.done()