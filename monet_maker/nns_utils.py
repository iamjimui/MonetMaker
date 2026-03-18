"""
Set of utility functions to work with nns, using k-d tree
"""

# Using cKDTree instead of KDtree because it's cython-based and faster
from scipy.spatial import cKDTree

class FlaggedKDTree:
	"""
	A class that extends the KDTree to keep track of flagged pixels
	"""
	def __init__(self, data, leafsize=10, update_ratio=1):
		# cKDTree is used for data queries
		self.kd_tree = cKDTree(data, leafsize=leafsize)

		# Keep track of flagged and visited data
		self.flagged_data = set()
		self.visited_data = set()

		self.current_dataset = data
		self.full_dataset = data
		self.update_ratio = update_ratio

	def query(self, point, delta=2):
		"""
		Queries the KD-tree for the nearest pixel
		"""
		# Query the tree to find the closest pixel
		nearest_indexes = self.kd_tree.query([point], delta)
		nearest_index = nearest_indexes[1]	# The first element is the distance, the second is the index

		# Get the coordinates of the nearest pixel
		nearest_pixel_coords = self.kd_tree.data[nearest_index[0]][delta-2]

		# Check if the pixel has been flagged, and retry with a higher delta if it has
		while self.is_pixel_flagged(nearest_pixel_coords) and delta < len(self.kd_tree.data):
			delta += 1
			nearest_indexes = self.kd_tree.query([point], delta)
			nearest_index = nearest_indexes[1]
			nearest_pixel_coords = self.kd_tree.data[nearest_index[0]][delta-2]

		TEST = self.is_pixel_flagged(nearest_pixel_coords)

		# Flag the pixel
		self.flagged_data.add(tuple(nearest_pixel_coords))
		self.visited_data.add(tuple(nearest_pixel_coords))

		# Debug prints
		# print(f"Flagged pixel {nearest_pixel_coords}")
		# print(f"Flagged {len(self.flagged_data)} nodes")
		# print(f"Visited {len(self.visited_data)} / {len(self.full_dataset)} nodes")

		# Update the KD-tree if necessary
		if self.should_update_tree() and len(self.visited_data) < len(self.full_dataset):
			self.update_kd_tree()

		return nearest_pixel_coords

	def is_pixel_flagged(self, pixel):
		"""
		Checks if a pixel has been flagged
		"""
		return tuple(pixel) in self.flagged_data

	def get_flagged_pixels(self):
		"""
		Returns the flagged pixels
		"""
		return self.flagged_data

	def get_unflagged_pixels(self):
		"""
		Returns the unflagged pixels
		"""
		return [pixel for pixel in self.current_dataset if tuple(pixel) not in self.flagged_data]

	def get_data(self):
		"""
		Returns the data
		"""
		return self.current_dataset

	def update_kd_tree(self):
		"""
		Recreates the KD-tree without the flagged pixels
		"""
		# Get the coordinates of the unflagged pixels
		unflagged_pixels = self.get_unflagged_pixels()

		# Recreate the KD-tree
		self.kd_tree = cKDTree(unflagged_pixels, leafsize=10)
		self.current_dataset = unflagged_pixels

		# Reset the flagged_pixels set
		self.flagged_data = set()

	def visited_nodes_count(self):
		"""
		Returns the number of visited nodes
		"""
		return len(self.visited_data)

	def total_nodes_count(self):
		"""
		Returns the total number of nodes
		"""
		return len(self.full_dataset)

	def should_update_tree(self):
		"""
		Check if the tree should be updated
		Update occurs each time the self.update_ratio of the total number of nodes is visited
		"""
		total_nodes = len(self.full_dataset)
		visited_nodes = len(self.flagged_data)

		return visited_nodes / total_nodes >= self.update_ratio
