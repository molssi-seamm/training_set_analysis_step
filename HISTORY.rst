=======
History
=======
2026.12.18 -- One energy per structure, from one model
   * The energy and stress for each structure now come from a single model, using
     molsystem's properties.reference(). Before, every matching kind of energy was
     added (e.g. both DfE0 and the total energy), a statistic such as ', stderr'
     could be picked up, and the stress was looked up separately.
   * Requires molsystem 2026.12.16 or later.
   * Bugfix: the energies were always in eV, whatever energy units were chosen, but
     were labeled with the units chosen; with the default kJ/mol they were ~96 times
     too small. Energies in E_h are now printed with enough digits.
   * Bugfix: without forces, only the coordinates of the last structure were kept, and
     the scatter plot of the coordinates failed.
   * The energy-units parameter has its own prompt and help, and the pair plot of the
     coordinates its title.
   * CI installs with uv from PyPI instead of conda; numpy, plotly and tabulate are
     now declared as requirements.

2026.3.1 -- Internal: switching from deprecated library pkg_resources to importlib

2025.11.26 -- Plug-in created using the SEAMM plug-in cookiecutter.
