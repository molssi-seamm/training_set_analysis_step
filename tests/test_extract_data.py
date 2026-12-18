"""The data extracted for the analysis: units, and structures without forces."""

import numpy as np
import pytest
from molsystem.system_db import SystemDB

from training_set_analysis_step import TrainingSetAnalysis

MODEL = "ORCA#DFT@WB97M-V/def2-TZVPD"


@pytest.fixture()
def db():
    db = SystemDB(filename="file:tsa_extract?mode=memory&cache=shared")
    db.properties.add(f"total energy#{MODEL}", units="E_h", noerror=True)
    yield db
    db.close()


def _water(db, name, energy=None, gradients=None):
    system = db.create_system(name=name)
    configuration = system.create_configuration(name=name)
    configuration.atoms.append(
        x=[0.0, 0.0, 0.76], y=[0.0, 0.76, 0.0], z=[0.0, 0.0, 0.0],
        symbol=["O", "H", "H"],
    )  # fmt: skip
    if energy is not None:
        configuration.properties.put(f"total energy#{MODEL}", energy)
    if gradients is not None:
        configuration.atoms.set_gradients(gradients)
    return configuration


@pytest.mark.parametrize(
    "units, factor",
    [("E_h", 1.0), ("eV", 27.211386), ("kJ/mol", 2625.4996), ("kcal/mol", 627.5095)],
)
def test_energies_are_in_the_units_chosen(db, units, factor):
    configuration = _water(db, "water", energy=-76.0)
    data = TrainingSetAnalysis()._extract_data({"energy units": units}, [configuration])
    assert data["Emodel"] == MODEL
    assert data["Es"][0] == pytest.approx(-76.0 * factor, rel=1e-6)


def test_forces_are_in_the_units_chosen(db):
    """Gradients are stored in kJ/mol/Å."""
    configuration = _water(db, "water", gradients=[[0.0, 0.0, 96.485332]] * 3)
    data = TrainingSetAnalysis()._extract_data({"energy units": "eV"}, [configuration])
    assert data["atom forces"] == pytest.approx([1.0] * 3, rel=1e-6)


def test_coordinates_of_every_structure_without_forces(db):
    """Without forces, only the last structure's coordinates were kept."""
    configurations = [_water(db, "first"), _water(db, "second")]
    data = TrainingSetAnalysis()._extract_data(
        {"energy units": "kJ/mol"}, configurations
    )
    assert "atom forces" not in data
    assert len(data["XYZs"]) == 6
    assert np.allclose(data["XYZs"], [0.0, 0.76, 0.76] * 2)
    assert (
        data["atom configuration names"] == ["first/first"] * 3 + ["second/second"] * 3
    )
    assert data["atom indices"] == [1, 2, 3] * 2
    assert data["atom names"] == ["O1", "H1", "H2"] * 2
