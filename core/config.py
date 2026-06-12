DEFAULT_CONFIG = {
    "method": "absolute",
    "algorithm": "jac",
    "n_el": 16,
    "dist_exc": 1,
    "step_meas": 1,
    "mesh_size": 0.1,
    "start_el": 0,
    "data_source": "remote",
    "data_url": "127.0.0.1:8100",
    "data_path": "",
    "baseline_file": "",
}

ALGORITHMS = {
    "absolute": ["jac"],
    "differential": ["bp", "jac", "svd", "greit"],
}
