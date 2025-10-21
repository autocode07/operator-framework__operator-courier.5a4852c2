import yaml
from operatorcourier.build import BuildCmd


class _literal(str):
    pass


def _literal_presenter(dumper, data):
    return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='|')


def _get_empty_formatted_bundle():
    return dict(
        data=dict(
            customResourceDefinitions='',
            clusterServiceVersions='',
            packages='',
        )
    )


def format_bundle(bundle):
    """
    Converts a bundle object into a push-ready bundle by
    changing list values of 'customResourceDefinitions',
    'clusterServiceVersions', and 'packages' into stringified yaml literals.

    This format is required by the Marketplace backend.

    :param bundle: A bundle object
    """

    formattedBundle = _get_empty_formatted_bundle()

    yaml.add_representer(_literal, _literal_presenter)

    if 'data' not in bundle:
        return formattedBundle

    # Format data fields as string literals to match backend expected format
    if bundle['data'].get('customResourceDefinitions'):
        formattedBundle['data']['customResourceDefinitions'] = _literal(
            yaml.dump(bundle['data']['customResourceDefinitions'],
                      default_flow_style=False))

    if 'clusterServiceVersions' in bundle['data']:
        # Format description and alm-examples
        clusterServiceVersions = []
        for csv in bundle['data']['clusterServiceVersions']:
            if csv.get('metadata', {}).get('annotations', {}).get('alm-examples'):
                csv['metadata']['annotations']['alm-examples'] = _literal(
                    csv['metadata']['annotations']['alm-examples'])

            if csv.get('spec', {}).get('description'):
                csv['spec']['description'] = _literal(csv['spec']['description'])

            clusterServiceVersions.append(csv)

        if clusterServiceVersions:
            formattedBundle['data']['clusterServiceVersions'] = _literal(
                yaml.dump(clusterServiceVersions, default_flow_style=False))

    if bundle['data'].get('packages'):
        formattedBundle['data']['packages'] = _literal(
            yaml.dump(bundle['data']['packages'], default_flow_style=False))

    return formattedBundle


import yaml

def unformat_bundle(formattedBundle):
    """
    Converts a push-ready bundle into a structured object by changing
    stringified yaml of 'customResourceDefinitions', 'clusterServiceVersions',
    and 'packages' into lists of objects.
    Undoing the format helps simplify bundle validation.

    :param formattedBundle: A push-ready bundle
    """
    if not formattedBundle:
        return formattedBundle
    
    # Create a copy to avoid modifying the original
    unformatted = formattedBundle.copy()
    
    # Fields that need to be converted from stringified YAML to objects
    yaml_fields = ['customResourceDefinitions', 'clusterServiceVersions', 'packages']
    
    for field in yaml_fields:
        if field in unformatted and isinstance(unformatted[field], str):
            try:
                # Parse the stringified YAML back into Python objects
                unformatted[field] = yaml.safe_load(unformatted[field])
            except yaml.YAMLError:
                # If YAML parsing fails, leave the field as is
                pass
    
    return unformatted
