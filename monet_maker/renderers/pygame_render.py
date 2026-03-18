"""
Set of rendering functions made for Pygame
"""
import time
import pygame
import numpy
from monet_maker.nns_utils import FlaggedKDTree
from monet_maker.image import (
	Image,
	LAYER_TYPE_CANNY
)

def init_pygame_screen(width: int, height: int):
	"""
	Initialise a Pygame space
	"""
	pygame.init()
	screen = pygame.display.set_mode(size=(width, height))
	screen.fill((255, 255, 255))
	pygame.display.set_caption("Monet Maker")
	pygame.display.update()

	return screen

def pygame_process_events():
	"""
	Processes the events in the pygame window
	Returns True if the window should stay open, False otherwise
	"""
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			return False

	return True

def pygame_await_input():
	"""
	Wait for the user to press a key
	"""
	while True:
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				pygame.quit()
				return False

def pygame_anim_render(image: Image, speed: int = 50):
	"""
	Displays the image with a line by line animation using pygame
	TODO: Make a variant using the opencv pixel data instead of the image path
	"""

	# Set up the display
	screen = init_pygame_screen(image.get_width(), image.get_height())

	drawn_lines = 0
	is_exiting = False

	# Number of lines to draw
	# Defines after how many lines we'll call display update
	lines_to_draw = speed

	pixels_iterator = image.iterator()

	for pixel in pixels_iterator:
		is_exiting = not pygame_process_events()
		if is_exiting:
			break

		coordinates, value = pixel
		width, height = coordinates
		if image.color == "GRAYSCALE":
			pixel_color = (value, value, value)
		else:
			pixel_color = tuple([value[2], value[1], value[0]])

		screen.set_at((width, height), pixel_color)
		drawn_lines += 1

		if drawn_lines == lines_to_draw:
			# Similar to display.flip() when no args are passed
			pygame.display.update()
			drawn_lines = 0

	# Wait for the user to close the window
	if not is_exiting:
		pygame_await_input()

# see https://stackoverflow.com/questions/48126771/nearest-neighbour-search-kdtree
# see https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KDTree.html
# see https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.query.html

def pygame_anim_nns_render(image: Image, speed: int = 50):
	"""
	Displays the image with an NNS animation using pygame
	"""
	# Load the image
	image_data = image.get_grayscale()

	image_height, image_width = image.get_size()

	# Set up the display
	screen = init_pygame_screen(image_width, image_height)

	# Convert the image to a list of pixels
	black_pixels_list = numpy.array(numpy.where(image_data < 128)).T
	drawn_pixels_list = set()

	kd_tree = FlaggedKDTree(black_pixels_list, 10)

	drawn_pixels_count = 0
	is_exiting = False

	# We keep the coordinates of the latest pixel drawn
	# so we can draw the next one
	nearest_pixel_coords = black_pixels_list[0]

	# Main loop
	while kd_tree.visited_nodes_count() < kd_tree.total_nodes_count():
		is_exiting = not pygame_process_events()
		if is_exiting:
			break

		nearest_pixel_coords = kd_tree.query(tuple(nearest_pixel_coords))

		screen.set_at(tuple([int(nearest_pixel_coords[1]), int(nearest_pixel_coords[0])]), (0, 0, 0))
		drawn_pixels_count += 1

		if drawn_pixels_count == speed or len(drawn_pixels_list) == len(black_pixels_list) - 1:
			# Similar to display.flip() when no args are passed
			# Should probably just update the pixels that have been drawn
			# but to be fair I'm way too lazy to do it
			pygame.display.update()
			drawn_pixels_count = 0

	pygame.display.update()
	print("finished")
	# Wait for the user to close the window
	if not is_exiting:
		pygame_await_input()

def pygame_nns_render_layer(screen: pygame.Surface, layer_data, speed: int):
	"""
	Render a layer of an image using pygame	
	"""
	# Convert the image to a list of pixels
	#layer_label, image_data = layer_data
	image_data = layer_data[1]
	#pixels_list = image_data
	if layer_data[0] == 'CANNY':
		pixels_list = numpy.array(numpy.where(image_data < 128)).T
	else:
		#Select only the elements with an alpha value of 255
		pixels_list = numpy.array(numpy.where(image_data[:, :, 3] == 255)).T
	drawn_pixels_list = set()

	print(f"Rendering layer {layer_data[0]}")

	#cv2.imshow("Monet Maker", image_data)
	#cv2.waitKey()

	kd_tree = FlaggedKDTree(pixels_list, 10, 0.1)

	drawn_pixels_count = 0
	is_exiting = False

	# We keep the coordinates of the latest pixel drawn
	# so we can draw the next one
	nearest_pixel_coords = pixels_list[0]

	# Main loop
	while kd_tree.visited_nodes_count() < kd_tree.total_nodes_count():
		is_exiting = not pygame_process_events()
		if is_exiting:
			break

		nearest_pixel_coords = kd_tree.query(tuple(nearest_pixel_coords))

		#print(nearest_pixel_coords)

		if layer_data[0] == 'CANNY':
			screen.set_at(tuple([int(nearest_pixel_coords[1]), int(nearest_pixel_coords[0])]), (0, 0, 0))
		else:
			pixel_data = image_data[int(nearest_pixel_coords[0]), int(nearest_pixel_coords[1])]
			pixel_data = (pixel_data[2], pixel_data[1], pixel_data[0])
			screen.set_at(tuple([int(nearest_pixel_coords[1]), int(nearest_pixel_coords[0])]), pixel_data)
		drawn_pixels_count += 1
		#pygame.display.update()

		if drawn_pixels_count == speed or len(drawn_pixels_list) == len(pixels_list) - 1:
			# Similar to display.flip() when no args are passed
			# Should probably just update the pixels that have been drawn
			# but to be fair I'm way too lazy to do it
			pygame.display.update()
			drawn_pixels_count = 0

def pygame_nns_layered_render(image: Image, speed: int = 50):
	"""
	Displays the image with an NNS animation using pygame and multiple
	layers of data sucessively drawn
	"""
	# Load the image
	image_height, image_width = image.get_size()

	# Set up the display
	screen = init_pygame_screen(image_width, image_height)
	is_exiting = False

	#Get current timestamp
	start_time = time.time()

	#image.reload_images()

	for layer in image.get_layers():
		is_exiting = not pygame_process_events()
		if is_exiting:
			break

		if layer[0] not in [LAYER_TYPE_CANNY] and not layer[0].startswith("COLOR"):
			continue

		pygame_nns_render_layer(screen, layer, speed)

	pygame.display.update()
	print("finished layered rendering")

	end_time = time.time()

	print(f"Rendering took {end_time - start_time} seconds")
	#Print the time taken to render the image in pretty format
	print(time.strftime("%H:%M:%S", time.gmtime(end_time - start_time)))

	# Wait for the user to close the window
	if not is_exiting:
		pygame_await_input()
