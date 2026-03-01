# -*- coding: utf-8 -*-

"""Non-graphical part of the Training Set Analysis step in a SEAMM flowchart"""

from fnmatch import fnmatchcase
import importlib
import json
import logging
import pprint  # noqa: F401
from re import fullmatch
import textwrap

import numpy as np  # noqa: F401
import numpy.linalg as LA
import plotly.graph_objects as go
from tabulate import tabulate

import training_set_analysis_step
import molsystem
import seamm
from seamm_util import ureg, Q_  # noqa: F401
import seamm_util.printing as printing
from seamm_util.printing import FormattedText as __

# In addition to the normal logger, two logger-like printing facilities are
# defined: "job" and "printer". "job" send output to the main job.out file for
# the job, and should be used very sparingly, typically to echo what this step
# will do in the initial summary of the job.
#
# "printer" sends output to the file "step.out" in this steps working
# directory, and is used for all normal output from this step.

logger = logging.getLogger(__name__)
job = printing.getPrinter()
printer = printing.getPrinter("Training Set Analysis")

# Add this module's properties to the standard properties
path = importlib.resources.files("training_set_analysis_step") / "data"
csv_file = path / "properties.csv"
if path.exists():
    molsystem.add_properties_from_file(csv_file)


class TrainingSetAnalysis(seamm.Node):
    """
    The non-graphical part of a Training Set Analysis step in a flowchart.

    Attributes
    ----------
    parser : configargparse.ArgParser
        The parser object.

    options : tuple
        It contains a two item tuple containing the populated namespace and the
        list of remaining argument strings.

    subflowchart : seamm.Flowchart
        A SEAMM Flowchart object that represents a subflowchart, if needed.

    parameters : TrainingSetAnalysisParameters
        The control parameters for Training Set Analysis.

    See Also
    --------
    TkTrainingSetAnalysis,
    TrainingSetAnalysis, TrainingSetAnalysisParameters
    """

    def __init__(
        self,
        flowchart=None,
        title="Training Set Analysis",
        extension=None,
        logger=logger,
    ):
        """A step for Training Set Analysis in a SEAMM flowchart.

        You may wish to change the title above, which is the string displayed
        in the box representing the step in the flowchart.

        Parameters
        ----------
        flowchart: seamm.Flowchart
            The non-graphical flowchart that contains this step.

        title: str
            The name displayed in the flowchart.
        extension: None
            Not yet implemented
        logger : Logger = logger
            The logger to use and pass to parent classes

        Returns
        -------
        None
        """
        logger.debug(f"Creating Training Set Analysis {self}")

        super().__init__(
            flowchart=flowchart,
            title="Training Set Analysis",
            extension=extension,
            module=__name__,
            logger=logger,
        )

        self._metadata = training_set_analysis_step.metadata
        self.parameters = training_set_analysis_step.TrainingSetAnalysisParameters()

    @property
    def version(self):
        """The semantic version of this module."""
        return training_set_analysis_step.__version__

    @property
    def git_revision(self):
        """The git version of this module."""
        return training_set_analysis_step.__git_revision__

    def description_text(self, P=None):
        """Create the text description of what this step will do.
        The dictionary of control values is passed in as P so that
        the code can test values, etc.

        Parameters
        ----------
        P: dict
            An optional dictionary of the current values of the control
            parameters.
        Returns
        -------
        str
            A description of the current step.
        """
        if not P:
            P = self.parameters.values_to_dict()

        text = ""
        structures = P["structures"]
        configurations = P["configurations"]
        if structures == "current configuration":
            text += "The current configuration"
        elif structures == "current system":
            if configurations == "all":
                text += "All configurations of the current system"
            elif "matching glob" in configurations:
                text += (
                    "Configurations of the current system that match the glob "
                    "expression '{configuration glob}'"
                )
            elif "matching regexp" in configurations:
                text += (
                    "Configurations of the current system that match the regular "
                    "expression '{configuration glob}'"
                )
            else:
                tmp = (
                    configurations[0:20] + "..."
                    if len(configurations) > 20
                    else configurations
                )
                text += (
                    f"Configurations of the current system in the list given by {tmp}"
                )
        elif structures == "list of configurations":
            if self.is_expr(configurations):
                text += f"Configurations in the list given by {configurations}"
            else:
                tmp = (
                    configurations[0:20] + "..."
                    if len(configurations) > 20
                    else configurations
                )
                text += f"Configurations in the list given by {tmp}"
        else:
            if configurations == "all":
                text += "All configurations"
            elif "matching glob" in configurations:
                text += (
                    "Configurations that match the glob expression "
                    " '{configuration glob}'"
                )
            elif "matching regexp" in configurations:
                text += (
                    "Configurations that match the regular expression "
                    " '{configuration regexp}'"
                )
            elif self.is_expr(configurations):
                text += f"Configurations in the list given by {configurations}"
            else:
                tmp = (
                    configurations[0:20] + "..."
                    if len(configurations) > 20
                    else configurations
                )
                text += f"Configurations '{tmp}'"

            if structures == "all systems":
                text += " in any system"
            elif "matching glob" in structures:
                text += " in systems matching the glob expression {system glob}"
            elif "matching regexp" in structures:
                text += " in systems matching the regular expression {system regexp}"
            else:
                if self.is_expr(structures):
                    text += f" in systems given by {structures}"
                else:
                    tmp = (
                        structures[0:20] + "..." if len(structures) > 20 else structures
                    )
                    text += f" in the systems '{tmp}'"
        if P["compare"] != "no":
            text += " will be compared to "
            structures = P["2nd structures"]
            configurations = P["2nd configurations"]
            if structures == "current configuration":
                text += "the current configuration"
            elif structures == "current system":
                if configurations == "all":
                    text += "all configurations of the current system"
                elif "matching glob" in configurations:
                    text += (
                        "configurations of the current system that match the glob "
                        "expression '{configuration glob}'"
                    )
                elif "matching regexp" in configurations:
                    text += (
                        "configurations of the current system that match the regular "
                        "expression '{configuration glob}'"
                    )
                else:
                    tmp = (
                        configurations[0:40] + "..."
                        if len(configurations) > 40
                        else configurations
                    )
                    text += (
                        "configurations of the current system in the list given"
                        f"by {tmp}"
                    )
            elif structures == "list of configurations":
                if self.is_expr(configurations):
                    text += f"configurations in the list given by {configurations}"
                else:
                    tmp = (
                        configurations[0:40] + "..."
                        if len(configurations) > 40
                        else configurations
                    )
                    text += f"configurations in the list given by {tmp}"
            else:
                if configurations == "all":
                    text += "all configurations"
                elif "matching glob" in configurations:
                    text += (
                        "configurations that match the glob expression "
                        " '{configuration glob}'"
                    )
                elif "matching regexp" in configurations:
                    text += (
                        "configurations that match the regular expression "
                        " '{configuration regexp}'"
                    )
                elif self.is_expr(configurations):
                    text += f"configurations in the list given by {configurations}"
                else:
                    tmp = (
                        configurations[0:40] + "..."
                        if len(configurations) > 40
                        else configurations
                    )
                    text += f"Configurations '{tmp}'"

                if structures == "all systems":
                    text += " in any system"
                elif "matching glob" in structures:
                    text += " in systems matching the glob expression {system glob}"
                elif "matching regexp" in structures:
                    text += (
                        " in systems matching the regular expression {system regexp}"
                    )
                else:
                    if self.is_expr(structures):
                        text += f" in systems given by {structures}"
                    else:
                        tmp = (
                            structures[0:40] + "..."
                            if len(structures) > 40
                            else structures
                        )
                        text += f" in the systems '{tmp}'"
        else:
            text += " will be analyzed."

        return self.header + "\n" + __(text, **P, indent=4 * " ").__str__()

    def run(self):
        """Run a Training Set Analysis step.

        Parameters
        ----------
        None

        Returns
        -------
        seamm.Node
            The next node object in the flowchart.
        """
        next_node = super().run(printer)
        # Get the values of the parameters, dereferencing any variables
        P = self.parameters.current_values_to_dict(
            context=seamm.flowchart_variables._data
        )

        # Print what we are doing
        printer.important(__(self.description_text(P), indent=self.indent))

        directory = self.wd
        directory.mkdir(parents=True, exist_ok=True)

        # Get the current system and configuration
        system, configuration = self.get_system_configuration(None)

        # Work out the configurations to analyze
        configurations = self._find_configurations(P, second=False)
        configurations2 = (
            self._find_configurations(P, second=True) if P["compare"] else None
        )

        self.analyze(P, configurations=configurations, configurations2=configurations2)

        # Put any requested results into variables or tables
        # self.store_results(
        #     configuration=configuration,
        #     data=data,
        # )
        # Add other citations here or in the appropriate place in the code.
        # Add the bibtex to data/references.bib, and add a self.reference.cite
        # similar to the above to actually add the citation to the references.

        return next_node

    def analyze(
        self,
        P,
        indent="",
        configurations=None,
        configurations2=None,
        **kwargs,
    ):
        """Analyze the structures

        Also print important results to the local step.out file using
        "printer".

        Parameters
        ----------
        indent: str
            An extra indentation for the output
        """
        # Get the first set of data
        text = f"Analyzing {len(configurations)} configurations."
        data = self._extract_data(P, configurations)
        if "Emodel" in data:
            Emodel = data["Emodel"]
            if "Smodel" in data:
                Smodel = data["Smodel"]
                if Smodel == Emodel:
                    text += f" The energies and stresses are labeled as '{Emodel}'."
                else:
                    text += f" The energies are labeled as '{Emodel}'"
                    text += f"; the stresses, '{Smodel}'."
            else:
                text += f" The energies are labeled as '{Emodel}'."
        elif "Smodel" in data:
            Smodel = data["Smodel"]
            text += f" The stresses are labeled as '{Smodel}'."

        # And second set for comparisons
        if P["compare"]:
            text += (
                " Comparing the first set of configuration against"
                f" {len(configurations2)} configurations."
            )
            data2 = self._extract_data(P, configurations2)
            if "Emodel" in data2:
                Emodel2 = data2["Emodel"]
                if "Smodel" in data2:
                    Smodel2 = data2["Smodel"]
                    if Smodel2 == Emodel2:
                        text += (
                            f" The energies and stresses are labeled as '{Emodel2}'."
                        )
                    else:
                        text += f" The energies are labeled as '{Emodel2}'"
                        text += f"; the stresses, '{Smodel2}'."
                else:
                    text += f" The energies are labeled as '{Emodel2}'."
            elif "Smodel" in data2:
                Smodel2 = data2["Smodel"]
                text += f" The stresses are labeled as '{Smodel2}'."

            printer.normal(__(text, indent=4 * " ", wrap=True, dedent=False))
            text = ""

            # Subtract the second set of data from the first
            data3 = {}
            for key, item in data2.items():
                if key.endswith("model"):
                    data3[key + "2"] = item
                    if key in data:
                        data3[key + "1"] = data[key]
                elif key in ("Es", "XYZs", "atom forces", "stresses"):
                    if key in data:
                        data3[key] = item - data[key]
                else:
                    data3[key] = item

            to_analyze = data3
            self._analyze_delta(P, data3)

            # And the pairplots
            self._pair_plots(P, data, data2)
        else:
            to_analyze = data

            printer.normal(__(text, indent=4 * " ", wrap=True, dedent=False))
            text = ""

        # Let's plot the scatter plots
        self._plot_scatter(P, to_analyze)

        if text != "":
            printer.normal(__(text, indent=4 * " ", wrap=True, dedent=False))

    def _analyze_delta(self, P, data):
        """Analyze the error between two data sets.

        Parameters
        ----------
        P : {str: any}
            The dictionary of control parameters.

        data : {str: ndarray or [str]}
            The difference data to analyze
        """
        model1 = data["Emodel1"] if "Emodel1" in data else "unknown"
        model2 = data["Emodel2"] if "Emodel2" in data else "unknown"

        energy_units = P["energy units"]
        if energy_units == "eV":
            fmt = ".3f"
        else:
            fmt = ".1f"
        text = ""

        table = {
            "Error Measure": ["Mean Biased", "Mean Absolute", "RMS", "Max Absolute"],
        }

        # Coordinate vectors
        align = ["center"]
        tmp = data["XYZs"]
        XYZmbe = np.mean(tmp)
        XYZmae = np.mean(np.abs(tmp))
        XYZrms = np.sqrt(np.mean(tmp**2))
        XYZmaxae = np.max(np.abs(tmp))
        table["Coordinates"] = [
            f"{XYZmbe:{fmt}}",
            f"{XYZmae:{fmt}}",
            f"{XYZrms:{fmt}}",
            f"{XYZmaxae:{fmt}}",
        ]
        table["Units"] = ["Å"] * 4
        align.append("decimal")
        align.append("center")

        if "Es" in data:
            tmp = data["Es"]
            Embe = np.mean(tmp)
            Emae = np.mean(np.abs(tmp))
            Erms = np.sqrt(np.mean(tmp**2))
            Emaxae = np.max(np.abs(tmp))
            table["Energy"] = [
                f"{Embe:{fmt}}",
                f"{Emae:{fmt}}",
                f"{Erms:{fmt}}",
                f"{Emaxae:{fmt}}",
            ]
            table["E Units"] = [energy_units] * 4
            align.append("decimal")
            align.append("center")

        if "atom forces" in data:
            tmp = data["atom forces"]
            Fmbe = np.mean(tmp)
            Fmae = np.mean(np.abs(tmp))
            Frms = np.sqrt(np.mean(tmp**2))
            Fmaxae = np.max(np.abs(tmp))
            table["Forces"] = [
                f"{Fmbe:{fmt}}",
                f"{Fmae:{fmt}}",
                f"{Frms:{fmt}}",
                f"{Fmaxae:{fmt}}",
            ]
            table["Force Units"] = [energy_units + "/Å"] * 4
            align.append("decimal")
            align.append("center")

        if "stresses" in data:
            sfmt = ".3f"
            stresses = data["stresses"]
            for i, S in enumerate(["Sxx", "Syy", "Szz", "Syz", "Sxz", "Sxy"]):
                tmp = stresses[:, i]
                Smbe = np.mean(tmp)
                Smae = np.mean(np.abs(tmp))
                Srms = np.sqrt(np.mean(tmp**2))
                Smaxae = np.max(np.abs(tmp))
                table[S] = [
                    f"{Smbe:{sfmt}}",
                    f"{Smae:{sfmt}}",
                    f"{Srms:{sfmt}}",
                    f"{Smaxae:{sfmt}}",
                ]
                align.append("decimal")
            table["Stress Units"] = ["GPa"] * 4
            align.append("center")

        tmp = tabulate(
            table,
            headers="keys",
            tablefmt="rounded_outline",
            colalign=align,
            disable_numparse=True,
        )
        length = len(tmp.splitlines()[0])
        text_lines = []
        text_lines.append(f"Error measures for {model2}".center(length))
        text_lines.append(f"vs {model1}".center(length))
        text_lines.append(tmp)
        text += textwrap.indent("\n".join(text_lines), 4 * " ")
        printer.normal(text)

    def _extract_data(self, P, configurations):
        """Extract the energies, forces, and stresses from a list of configurations.

        Parameters
        ----------
        P : {str: any}
            The dictionary of control parameters.

        configurations : [molsystem._Configuration]
            The list of configurations

        Returns
        -------
        results : {str: [any]}
            A dictionary of labeled vectors of data
        """
        energy_units = P["energy units"]

        XYZs = None
        Es = []
        atom_forces = None
        stresses = []
        configuration_names = []
        atom_configuration_names = []
        atom_indices = []
        atom_names = []

        data = {}
        for configuration in configurations:
            configuration_name = f"{configuration.system.name}/{configuration.name}"
            configuration_names.append(configuration_name)
            # See if the energy exists as a property. May be "potential energy"
            for prop in (
                "DfE0*",
                "enthalpy of formation*",
                "potential energy*",
                "E#*",
                "total energy*",
                "energy*",
            ):
                available = configuration.properties.list(prop)
                if len(available) > 0:
                    # If there are more than one, take the latest as it is the most
                    # likely one the user wants.
                    key = available[-1]
                    if "#" in key:
                        data["Emodel"] = key.split("#", maxsplit=1)[1]
                    E = configuration.properties.get(key)[key]["value"]
                    units = configuration.properties.units(available[-1])
                    E *= Q_(units).m_as("eV")
                    Es.append(E)

            # Coordinates
            atoms = configuration.atoms
            atom_names.extend(atoms.get_names())
            XYZ = atoms.get_coordinates(fractionals=False, as_array=True)
            norms = LA.norm(XYZ, axis=1)
            for i in range(1, len(norms) + 1):
                atom_indices.append(i)
                atom_configuration_names.append(configuration_name)
            if atom_forces is None:
                XYZs = norms
            else:
                XYZs = np.append(XYZs, norms, axis=0)

            # Gradients
            atoms = configuration.atoms
            if atoms.have_gradients:
                gradients = atoms.get_gradients(fractionals=False, as_array=True)
                gradients *= Q_("kJ/mol/Å").m_as(f"{energy_units}/Å")
                norms = LA.norm(gradients, axis=1)
                if atom_forces is None:
                    atom_forces = norms
                else:
                    atom_forces = np.append(atom_forces, norms, axis=0)

            if configuration.periodicity == 3:
                # Stress
                available = configuration.properties.list("stress*")
                if len(available) > 0:
                    # If there are more than one, take the latest as it is the most
                    # likely one the user wants.
                    key = available[-1]
                    if "#" in key:
                        data["Smodel"] = key.split("#", maxsplit=1)[1]
                    units = configuration.properties.units(key)
                    stress = configuration.properties.get(key)[key]["value"]
                    factor = Q_(units).m_as("GPa")
                    stresses.append([factor * s for s in stress])

        data["configuration names"] = configuration_names
        data["XYZs"] = XYZs
        if len(Es) > 0:
            data["Es"] = np.array(Es)
        if atom_forces is not None:
            data["atom forces"] = atom_forces
            data["atom configuration names"] = atom_configuration_names
            data["atom indices"] = atom_indices
            data["atom names"] = atom_names
        if len(stresses) > 0:
            data["stresses"] = np.array(stresses)

        return data

    def _find_configurations(self, P, second=False):
        """Work out the list of configurations to use.

        Parameters
        ----------
        P : [str: any]
            The control parameters as a dictionary

        second : bool
            Whether this is the second set of configurations for a comparison.
            default: False

        Returns
        -------
        configurations : [molsystem._Configuration]
        """
        prefix = "2nd " if second else ""
        result = []
        # Get the current system and configuration
        system, configuration = self.get_system_configuration(None)
        system_db = system.system_db

        structures = P[prefix + "structures"]
        configurations = P[prefix + "configurations"]
        if structures == "current configuration":
            result.append(configuration)
        elif structures == "current system":
            if configurations == "all":
                result = system.configurations
            elif "matching glob" in configurations:
                pattern = P[prefix + "configuration glob"]
                result = [
                    c for c in system.configurations if fnmatchcase(c.name, pattern)
                ]
            elif "matching regexp" in configurations:
                pattern = P[prefix + "configuration regexp"]
                result = [
                    c for c in system.configurations if fullmatch(pattern, c.name)
                ]
            else:
                result = [c for c in system.configurations if c.name in configurations]
        elif structures == "list of configurations":
            result = [c for c in system.configurations if c.name in configurations]
        else:
            if structures == "all systems":
                systems = system_db.systems
            elif "matching glob" in structures:
                pattern = P[prefix + "system glob"]
                systems = [s for s in system_db.systems if fnmatchcase(s.name, pattern)]
            elif "matching regexp" in structures:
                pattern = P[prefix + "system regexp"]
                systems = [s for s in system_db.systems if fullmatch(pattern, s.name)]
            else:
                systems = [s for s in system_db.systems if s.name in structures]

            if configurations == "all":
                result = [c for s in systems for c in s.configurations]
            elif "matching glob" in configurations:
                pattern = P[prefix + "configuration glob"]
                result = [
                    c
                    for s in systems
                    for c in s.configurations
                    if fnmatchcase(c.name, pattern)
                ]
            elif "matching regexp" in configurations:
                pattern = P[prefix + "configuration regexp"]
                result = [
                    c
                    for s in systems
                    for c in s.configurations
                    if fullmatch(pattern, c.name)
                ]
            else:
                result = [
                    c
                    for s in systems
                    for c in s.configurations
                    if c.name in configurations
                ]
        return result

    def _plot_scatter(self, P, data):
        """Create the scatter plots.

        Parameters
        ----------
        P : {str: any}
            The control parameters

        data : {str: ndarray or [str]}
            The data to plot
        """
        energy_units = P["energy units"]

        # Coordinates
        xs = [*range(1, len(data["XYZs"]) + 1)]
        XYZfig = go.Figure()
        XYZfig.update_layout(
            title=dict(
                text="Scatter Plot of the Coordinates of the Atoms",
                x=0.5,
                xanchor="center",
                y=0.95,
                yanchor="top",
            ),
            xaxis=dict(
                title=dict(
                    text="Data Point",
                )
            ),
            yaxis=dict(
                title=dict(
                    text="Coordinates (Å)",
                )
            ),
        )
        XYZfig.add_scatter(
            x=xs,
            y=data["XYZs"].tolist(),
            name="|F|",
            mode="markers",
            customdata=[
                *zip(
                    data["atom configuration names"],
                    data["atom indices"],
                    data["atom names"],
                )
            ],
            hovertemplate=(
                "%{x:,.0f}: %{y:.2f} Å<extra></extra><br>"
                "%{customdata[0]}<br>atom %{customdata[1]}: %{customdata[2]}"
            ),
        )
        path = self.wd / "Scatter plot of coordinates.html"
        with path.with_suffix(".graph").open("w") as fd:
            json.dump(XYZfig.to_dict(), fd)
        XYZfig.write_html(path, include_plotlyjs="cdn")

        if "Es" in data:
            xs = [*range(1, len(data["Es"]) + 1)]
            Efig = go.Figure()
            Efig.update_layout(
                title=dict(
                    text="Scatter plot of the Energy",
                    x=0.5,
                    xanchor="center",
                    y=0.95,
                    yanchor="top",
                ),
                xaxis=dict(
                    title=dict(
                        text="Data Point",
                    )
                ),
                yaxis=dict(
                    title=dict(
                        text=f"Energy ({energy_units})",
                    )
                ),
            )
            Efig.add_scatter(
                x=[*range(len(data["Es"]))],
                y=data["Es"].tolist(),
                name="E",
                mode="markers",
                text=data["configuration names"],
                hovertemplate="%{x}: %{y:.2f} eV<extra></extra><br>%{text}",
            )
            path = self.wd / "Scatter plot of energies.html"
            with path.with_suffix(".graph").open("w") as fd:
                json.dump(Efig.to_dict(), fd)
            Efig.write_html(path, include_plotlyjs="cdn")
        if "atom forces" in data:
            xs = [*range(1, len(data["atom forces"]) + 1)]
            Gfig = go.Figure()
            Gfig.update_layout(
                title=dict(
                    text="Scatter Plot of the Magnitude of the Forces by Atom",
                    x=0.5,
                    xanchor="center",
                    y=0.95,
                    yanchor="top",
                ),
                xaxis=dict(
                    title=dict(
                        text="Data Point",
                    )
                ),
                yaxis=dict(
                    title=dict(
                        text=f"Magnitude of Atomic Force ({energy_units}/Å)",
                    )
                ),
            )
            Gfig.add_scatter(
                x=xs,
                y=data["atom forces"].tolist(),
                name="|F|",
                mode="markers",
                customdata=[
                    *zip(
                        data["atom configuration names"],
                        data["atom indices"],
                        data["atom names"],
                    )
                ],
                hovertemplate=(
                    "%{x:,.0f}: %{y:.2f} eV/Å<extra></extra><br>"
                    "%{customdata[0]}<br>atom %{customdata[1]}: %{customdata[2]}"
                ),
            )
            path = self.wd / "Scatter plot of forces.html"
            with path.with_suffix(".graph").open("w") as fd:
                json.dump(Gfig.to_dict(), fd)
            Gfig.write_html(path, include_plotlyjs="cdn")
        if "stresses" in data:
            xs = [*range(1, len(data["stresses"]) + 1)]
            Sfig = go.Figure()
            Gfig.update_layout(
                title=dict(
                    text="Scatter Plot of the Stress Components",
                    x=0.5,
                    xanchor="center",
                    y=0.95,
                    yanchor="top",
                ),
                xaxis=dict(
                    title=dict(
                        text="Data Point",
                    )
                ),
                yaxis=dict(
                    title=dict(
                        text="Stress (GPa)",
                    )
                ),
            )
            for i, S in enumerate(["Sxx", "Syy", "Szz", "Syz", "Sxz", "Sxy"]):
                Sfig.add_scatter(
                    x=xs,
                    y=data["stresses"][:, i].tolist(),
                    name=S,
                    mode="markers",
                    text=data["configuration names"],
                    meta=[S],
                    hovertemplate=(
                        "%{x:,.0f}: %{meta[0]}=%{y:.2f} GPa<extra></extra><br>%{text}"
                    ),
                )
            path = self.wd / "Scatter plot of stresses.html"
            with path.with_suffix(".graph").open("w") as fd:
                json.dump(Sfig.to_dict(), fd)
            Sfig.write_html(path, include_plotlyjs="cdn")

    def _pair_plots(self, P, data1, data2):
        """Generate pairplots for the data.

        Parameters
        ----------
        P : {str: any}
            The control parameters

        data1 : {str: ndarray or [str]}
            The reference data

        data2 : {str: ndarray or [str]}
            The second set of data
        """
        energy_units = P["energy units"]

        # Coordinate pairplot
        XYZmodel1 = data1["Emodel"] if "Emodel" in data1 else "unknown model"
        XYZmodel2 = data2["Emodel"] if "Emodel" in data2 else "unknown model"

        XYZfig = go.Figure()
        XYZfig.update_layout(
            title=dict(
                text="Pairplot of the XYZorces",
                x=0.5,
                xanchor="center",
                y=0.95,
                yanchor="top",
            ),
        )
        XYZtrace = go.Splom(
            dimensions=[
                dict(
                    label=f"{XYZmodel1} coordinates (Å) ",
                    values=data1["XYZs"].tolist(),
                ),
                dict(
                    label=f"{XYZmodel2} coordinates (Å) ",
                    values=data2["XYZs"].tolist(),
                ),
            ],
            customdata=[
                *zip(
                    data1["atom configuration names"],
                    data1["atom indices"],
                    data1["atom names"],
                )
            ],
            hovertemplate=(
                "%{x:.2f} - %{y:.2f} Å<extra></extra><br>"
                "%{customdata[0]}<br>atom %{customdata[1]}: %{customdata[2]}"
            ),
        )
        XYZfig.add_trace(XYZtrace)
        path = self.wd / "Pairplot of coordinates.html"
        with path.with_suffix(".graph").open("w") as fd:
            json.dump(XYZfig.to_dict(), fd)
        XYZfig.write_html(path, include_plotlyjs="cdn")

        if "Es" in data1 and "Es" in data2:
            Emodel1 = data1["Emodel"] if "Emodel" in data1 else "unknown model"
            Emodel2 = data2["Emodel"] if "Emodel" in data2 else "unknown model"
            Efig = go.Figure()
            Efig.update_layout(
                title=dict(
                    text="Pairplot of the Energy",
                    x=0.5,
                    xanchor="center",
                    y=0.95,
                    yanchor="top",
                ),
            )
            Etrace = go.Splom(
                dimensions=[
                    dict(
                        label=f"{Emodel1} Energy ({energy_units}) ",
                        values=data1["Es"].tolist(),
                    ),
                    dict(
                        label=f"{Emodel2} Energy ({energy_units}) ",
                        values=data2["Es"].tolist(),
                    ),
                ],
                text=data1["configuration names"],
                hovertemplate="%{x:.2f} - %{y:.2f} eV<extra></extra><br>%{text}",
            )
            Efig.add_trace(Etrace)
            path = self.wd / "Pairplot of energies.html"
            with path.with_suffix(".graph").open("w") as fd:
                json.dump(Efig.to_dict(), fd)
            Efig.write_html(path, include_plotlyjs="cdn")

        if "atom forces" in data1 and "atom forces" in data2:
            Fmodel1 = data1["Emodel"] if "Emodel" in data1 else "unknown model"
            Fmodel2 = data2["Emodel"] if "Emodel" in data2 else "unknown model"

            Ffig = go.Figure()
            Ffig.update_layout(
                title=dict(
                    text="Pairplot of the Forces",
                    x=0.5,
                    xanchor="center",
                    y=0.95,
                    yanchor="top",
                ),
            )
            Ftrace = go.Splom(
                dimensions=[
                    dict(
                        label=f"{Fmodel1} Forces ({energy_units}/Å) ",
                        values=data1["atom forces"].tolist(),
                        axis=dict(matches=True),
                    ),
                    dict(
                        label=f"{Fmodel2} Forces ({energy_units}/Å) ",
                        values=data2["atom forces"].tolist(),
                        axis=dict(matches=True),
                    ),
                ],
                customdata=[
                    *zip(
                        data1["atom configuration names"],
                        data1["atom indices"],
                        data1["atom names"],
                    )
                ],
                hovertemplate=(
                    "%{x:.2f} - %{y:.2f} eV/Å<extra></extra><br>"
                    "%{customdata[0]}<br>atom %{customdata[1]}: %{customdata[2]}"
                ),
            )
            Ffig.add_trace(Ftrace)
            path = self.wd / "Pairplot of forces.html"
            with path.with_suffix(".graph").open("w") as fd:
                json.dump(Ffig.to_dict(), fd)
            Ffig.write_html(path, include_plotlyjs="cdn")
