===================================
SEAMM Training Set Analysis Plug-in
===================================

.. image:: https://img.shields.io/github/issues-pr-raw/molssi-seamm/training_set_analysis_step
   :target: https://github.com/molssi-seamm/training_set_analysis_step/pulls
   :alt: GitHub pull requests

.. image:: https://github.com/molssi-seamm/training_set_analysis_step/workflows/CI/badge.svg
   :target: https://github.com/molssi-seamm/training_set_analysis_step/actions
   :alt: Build Status

.. image:: https://codecov.io/gh/molssi-seamm/training_set_analysis_step/branch/master/graph/badge.svg
   :target: https://codecov.io/gh/molssi-seamm/training_set_analysis_step
   :alt: Code Coverage

.. image:: https://github.com/molssi-seamm/training_set_analysis_step/workflows/CodeQL/badge.svg
   :target: https://github.com/molssi-seamm/training_set_analysis_step/security/code-scanning
   :alt: Code Quality

.. image:: https://github.com/molssi-seamm/training_set_analysis_step/workflows/Release/badge.svg
   :target: https://molssi-seamm.github.io/training_set_analysis_step/index.html
   :alt: Documentation Status

.. image:: https://img.shields.io/pypi/v/training_set_analysis_step.svg
   :target: https://pypi.python.org/pypi/training_set_analysis_step
   :alt: PyPi VERSION

A SEAMM plug-in for analyzing the data in training sets

* Free software: BSD-3-Clause
* Documentation: https://molssi-seamm.github.io/training_set_analysis_step/index.html
* Code: https://github.com/molssi-seamm/training_set_analysis_step

Features
--------

The Training Set Analysis step looks at the structures in a training set for a
machine-learned force field, as stored in SEAMM's database, and either describes one set or
compares two sets of the same structures labeled with different models.

* **Choosing the structures:** the current configuration, all configurations of the current
  system, all systems, systems or configurations whose names match a glob or regular
  expression, or a list of configurations.
* **One energy, forces and stress per structure, from one model:** for each structure the
  energy and stress are taken from the same model (the one stored last), using the
  preferred kind of energy that is present, and the forces from the atoms' gradients. The
  output says which model labeled each set.
* **Scatter plots** of the per-atom coordinate norms, the energies, the per-atom force
  norms and the six stress components, so outliers stand out. Hovering over a point shows
  the system, configuration and atom it came from.
* **Comparing two labelings** of the same structures, for example a force field against
  the reference quantum chemistry:

  * a table of the mean signed, mean absolute, RMS and maximum absolute differences in the
    coordinates, energies, forces and each stress component;
  * pair plots of one set against the other for the coordinates, energies and forces;
  * scatter plots of the differences.

* **Units:** energies and forces in kJ/mol, kcal/mol, eV or E_h (per Å for forces);
  stresses in GPa.
* The plots are interactive Plotly graphs, viewable in the SEAMM Dashboard and as
  standalone HTML files in the step's directory.

Acknowledgements
----------------

This package was created with the `molssi-seamm/cookiecutter-seamm-plugin`_ tool, which
is based on the excellent Cookiecutter_.

.. _Cookiecutter: https://github.com/audreyr/cookiecutter
.. _`molssi-seamm/cookiecutter-seamm-plugin`: https://github.com/molssi-seamm/cookiecutter-seamm-plugin

Developed by the Molecular Sciences Software Institute (MolSSI_),
which receives funding from the `National Science Foundation`_ under
award CHE-2136142.

.. _MolSSI: https://molssi.org
.. _`National Science Foundation`: https://www.nsf.gov
