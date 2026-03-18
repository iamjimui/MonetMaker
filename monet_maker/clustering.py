"""
Set of clustering helper functions
"""
import cv2
import numpy
from sklearn.cluster import KMeans
from scipy.spatial.distance import cdist
from sklearn.metrics import silhouette_score
from .image import Image

# Doesn't really works, finds too few layers count
def find_optimal_layers_count(image: Image, max_num_layers: int):
	"""
	Get the optimal number of clusters to partition the pixels
	in the image into
	"""
	image_data = image.get_data()

	# If the image has 4 components, remove the Alpha
	if image_data.shape[2] == 4:
		image_data = image_data[:, :, :3]

	# Reshape the image
	pixels = image_data.reshape((-1, 3))  # Flatten to pixels x RGB

	distortions = []
	for num_layers in range(1, max_num_layers + 1):
		kmeans = KMeans(n_clusters=num_layers)
		kmeans.fit(pixels)
		pixel_dist = cdist(pixels, kmeans.cluster_centers_, 'euclidean')
		distortions.append(sum(numpy.min(pixel_dist, axis=1)) / pixels.shape[0])

	# Find the elbow in the plot
	# The optimal number of layers is where the distortion starts to decrease more slowly
	optimal_num_layers = numpy.argmin(numpy.diff(distortions)) + 1
	return optimal_num_layers

# see https://towardsdatascience.com/image-color-segmentation-by-k-means-clustering-algorithm-5792e563f26e
def partition_image_by_colors(image: Image, num_layers: int):
	""""
	Partition the number of pixels in the image into clusters
	"""
	#num_layers = find_optimal_layers_count(image, max_num_layers) + 10
	image_data = image.get_data()

	width, height, depth = image.get_dimensions()

	# We ditch the alpha channel if it exists
	if depth == 4:
		image_data = image_data[:, :, :3]

	# Reshape the image
	# Flatten to pixels x RGB
	pixels = image_data.reshape((-1, 3))

	# Apply K-means clustering
	kmeans = KMeans(n_clusters=num_layers)
	kmeans.fit(pixels)

	# Initialize lists to store pixels for each layer
	# List should be in the same format as a cv2 Mat
	layers = [numpy.zeros((height, width, 4), dtype=numpy.uint8) for _ in range(num_layers)]

	# Assign each pixel to a cluster
	labels = kmeans.labels_
	print(labels)
	for i, (label, pixel) in enumerate(zip(labels, pixels)):
		y = i // width
		x = i % width
		pixel_data_with_alpha = numpy.append(pixel, 255)
		layers[label][y, x] = pixel_data_with_alpha

	return layers

def add_color_layers(image: Image, num_layers: int):
	"""
	Adds color layers to the image
	"""
	layers = partition_image_by_colors(image, num_layers)

	for(layer_index, layer) in enumerate(layers):
		image.add_layer(f"COLOR{layer_index}", layer)
