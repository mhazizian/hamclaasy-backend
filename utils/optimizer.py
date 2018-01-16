import subprocess
from os.path import join, basename, dirname, splitext
from os import remove
from uuid import uuid4


def image_optimizer(source_filepath, size='500x', out_type='resize',
                    quality=90, remove_source=True):
    orig_filename, file_ext = splitext(basename(source_filepath))
    converted_filename = str(uuid4()) + file_ext
    convert_filepath = join(dirname(source_filepath), converted_filename)

    convert_options = ''
    if out_type == 'crop':
        convert_options = '-resize "{}^" -gravity center -crop "{}+0+0" -quality {}'.format(
            size, size, quality)
    elif out_type == 'resize':
        convert_options = '-resize {} -quality {}'.format(size, quality)
    elif out_type == 'force_resize':
        convert_options = '-resize {}! -quality {}'.format(size, quality)

    # TODO: Convert input_file name to linux input_file
    convert_cmd = 'convert "{input_file}" {output_option} {output_file}'.format(
        input_file=source_filepath,
        output_option=convert_options,
        output_file=convert_filepath
    )
    subprocess.run(convert_cmd, shell=True)

    if remove_source:
        remove(source_filepath)

    return convert_filepath
