"""The one place where the window makes a specular result (K20, B1). Importing it imports no Qt.

``reflectivity(dataset, **options)`` gives, for a dataset that is not LIQREF's, the old engine's ``Reflectivity``
made with the options, as it is; for a LIQREF dataset (``qreduce.LRDataset``), the curve the model holds for the
dataset's run (``quicknxs/liqref/model.py``), with the dataset's ``origin`` and ``read_options`` put on it; the options
are not used. ``use(model)`` is how the window gives its model; ``model()`` gives back the one given, or, where none
was, an empty model made at the first call and kept (the exporter in ``qio.py`` can be reached without a window).
"""
_held = {}


def is_liqref(dataset):
    """True for a LIQREF dataset (an instance of ``qreduce.LRDataset``)."""
    from quicknxs.qreduce import LRDataset

    return isinstance(dataset, LRDataset)


def use(model):
    """The window gives its model."""
    _held["model"] = model


def model():
    """The model given, or an empty one made at the first call and kept."""
    if "model" not in _held:
        from quicknxs.liqref.model import Model

        _held["model"] = Model()
    return _held["model"]


def reflectivity(dataset, **options):
    """A specular result for ``dataset`` (B1)."""
    if not is_liqref(dataset):
        from quicknxs.qreduce import Reflectivity

        return Reflectivity(dataset, **options)
    curve = model().curve(dataset.number)
    curve.origin = getattr(dataset, "origin", None)
    curve.read_options = getattr(dataset, "read_options", None)
    return curve
