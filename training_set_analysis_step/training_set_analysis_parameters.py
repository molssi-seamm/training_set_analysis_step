# -*- coding: utf-8 -*-
"""
Control parameters for the Training Set Analysis step in a SEAMM flowchart
"""

import logging
import seamm
import pprint  # noqa: F401

logger = logging.getLogger(__name__)


class TrainingSetAnalysisParameters(seamm.Parameters):
    """
    The control parameters for Training Set Analysis.

    You need to replace the "time" entry in dictionary below these comments with the
    definitions of parameters to control this step. The keys are parameters for the
    current plugin,the values are dictionaries as outlined below.

    Examples
    --------
    ::

        parameters = {
            "time": {
                "default": 100.0,
                "kind": "float",
                "default_units": "ps",
                "enumeration": tuple(),
                "format_string": ".1f",
                "description": "Simulation time:",
                "help_text": ("The time to simulate in the dynamics run.")
            },
        }

    parameters : {str: {str: str}}
        A dictionary containing the parameters for the current step.
        Each key of the dictionary is a dictionary that contains the
        the following keys:

    parameters["default"] :
        The default value of the parameter, used to reset it.

    parameters["kind"] : enum()
        Specifies the kind of a variable. One of  "integer", "float", "string",
        "boolean", or "enum"

        While the "kind" of a variable might be a numeric value, it may still have
        enumerated custom values meaningful to the user. For instance, if the parameter
        is a convergence criterion for an optimizer, custom values like "normal",
        "precise", etc, might be adequate. In addition, any parameter can be set to a
        variable of expression, indicated by having "$" as the first character in the
        field. For example, $OPTIMIZER_CONV.

    parameters["default_units"] : str
        The default units, used for resetting the value.

    parameters["enumeration"] : tuple
        A tuple of enumerated values.

    parameters["format_string"] : str
        A format string for "pretty" output.

    parameters["description"] : str
        A short string used as a prompt in the GUI.

    parameters["help_text"] : str
        A longer string to display as help for the user.

    See Also
    --------
    TrainingSetAnalysis, TkTrainingSetAnalysis, TrainingSetAnalysis
    TrainingSetAnalysisParameters, Training Set AnalysisStep
    """

    parameters = {
        "compare": {
            "default": "no",
            "kind": "boolean",
            "default_units": "",
            "enumeration": ("yes", "no"),
            "format_string": "",
            "description": "Compare pairs of structures:",
            "help_text": "Whether to compare pairs of structures.",
        },
        "structures": {
            "default": "current configuration",
            "kind": "string",
            "default_units": "",
            "enumeration": (
                "current configuration",
                "current system",
                "all systems",
                "systems matching glob expression",
                "systems matching regexp",
                "list of configurations",
            ),
            "format_string": "s",
            "description": "Structures to analyze:",
            "help_text": "The set of structures to analyze",
        },
        "system glob": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "glob expression:",
            "help_text": "Use the systems that match the glob expression",
        },
        "system regexp": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "regular expression:",
            "help_text": "Use the systems that match the regular expression",
        },
        "configurations": {
            "default": "all",
            "kind": "string",
            "default_units": "",
            "enumeration": (
                "all",
                "matching glob expression",
                "matching regexp",
            ),
            "format_string": "s",
            "description": "Configuration(s) to analyze:",
            "help_text": "The configurations to analyze: a name, or 'all', etc.",
        },
        "configuration glob": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "glob expression:",
            "help_text": "Use the configurations that match the glob expression",
        },
        "configuration regexp": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "regular expression:",
            "help_text": "Use the configurations that match the regular expression",
        },
        "2nd structures": {
            "default": "current configuration",
            "kind": "string",
            "default_units": "",
            "enumeration": (
                "current configuration",
                "current system",
                "all systems",
                "systems matching glob expression",
                "systems match regexp",
                "list of configurations",
            ),
            "format_string": "s",
            "description": "2nd structure to compare:",
            "help_text": "The 2nd set of structures to compare and analyze",
        },
        "2nd system glob": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "glob expression:",
            "help_text": "Use the systems that match the glob expression",
        },
        "2nd system regexp": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "regular expression:",
            "help_text": "Use the systems that match the regular expression",
        },
        "2nd configurations": {
            "default": "all",
            "kind": "string",
            "default_units": "",
            "enumeration": (
                "Same name as 1st",
                "all",
                "matching glob expression",
                "matching regexp",
            ),
            "format_string": "s",
            "description": "2nd set of configurations to compare with:",
            "help_text": "The 2nd set of configurations to compare and analyze",
        },
        "2nd configuration glob": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "glob expression:",
            "help_text": "Use the configurations that match the glob expression",
        },
        "2nd configuration regexp": {
            "default": "*",
            "kind": "string",
            "default_units": "",
            "enumeration": tuple(),
            "format_string": "s",
            "description": "regular expression:",
            "help_text": "Use the configurations that match the regular expression",
        },
        "energy units": {
            "default": "kJ/mol",
            "kind": "string",
            "default_units": "",
            "enumeration": ("kJ/mol", "kcal/mol", "eV", "E_h"),
            "format_string": "s",
            "description": "regular expression:",
            "help_text": "Use the configurations that match the regular expression",
        },
    }

    def __init__(self, defaults={}, data=None):
        """
        Initialize the parameters, by default with the parameters defined above

        Parameters
        ----------
        defaults: dict
            A dictionary of parameters to initialize. The parameters
            above are used first and any given will override/add to them.
        data: dict
            A dictionary of keys and a subdictionary with value and units
            for updating the current, default values.

        Returns
        -------
        None
        """

        logger.debug("TrainingSetAnalysisParameters.__init__")

        super().__init__(
            defaults={**TrainingSetAnalysisParameters.parameters, **defaults}, data=data
        )
