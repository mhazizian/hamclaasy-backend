import subprocess
from uuid import uuid4
from os.path import join, splitext, basename
from os import remove


def image_optimizer(filepath, convert_path, size='500x', out_type='resize',
                    quality=90, remove_original=False):
    source_filepath = filepath
    orig_filename, file_ext = splitext(basename(source_filepath))
    converted_filename = str(uuid4()) + file_ext
    convert_filepath = join(convert_path, converted_filename)

    convert_options = ''
    if out_type == 'crop':
        convert_options = '-resize "{}^" -gravity center -crop "{}+0+0" -quality {}'.format(
            size, size, quality)
    elif out_type == 'resize':
        convert_options = '-resize {} -quality {}'.format(size, quality)
    elif out_type == 'force_resize':
        convert_options = '-resize {}! -quality {}'.format(size, quality)

    convert_cmd = 'convert {input_file} {output_option} {output_file}'.format(
        input_file=source_filepath,
        output_option=convert_options,
        output_file=convert_filepath
    )
    subprocess.run(convert_cmd, shell=True)

    # TODO: Remove file
    if remove_original:
        remove(filepath)

    return convert_filepath
