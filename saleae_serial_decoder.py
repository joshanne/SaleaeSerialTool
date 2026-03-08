import argparse
import os
import sys

def main():
    parser = argparse.ArgumentParser(description='Saleae Serial Export Binary Converter')
    parser.add_argument('--input', required=True, help='Input file path')
    parser.add_argument('--output', required=True, help='Output file path')
    parser.add_argument('--format', choices=['binary', 'text'], default='binary', help='Output format (default: binary)')
    parser.add_argument('--time-sep', type=float, default=80.0, help='Maximum duration in ms before starting a new line (only for text format, default: 80.0)')

    args = parser.parse_args()

    input_file = args.input
    output_file = args.output
    output_format = args.format
    time_sep_ms = args.time_sep
    time_sep_s = time_sep_ms / 1000.0

    if not os.path.exists(input_file):
        print(f"error: input file {input_file} does not exist")
        sys.exit(1)

    output_dir = os.path.dirname(os.path.abspath(output_file))
    if output_dir and not os.path.exists(output_dir):
        print(f"error: output file directory {output_dir} does not exist")
        sys.exit(1)

    row = 0
    last_time = None
    try:
        mode = 'wb' if output_format == 'binary' else 'w'
        with open(input_file, 'r') as reader, open(output_file, mode) as writer:
            for line in reader:
                row += 1
                if row == 1:
                    continue  # skip header row

                line = line.strip()
                if not line:
                    continue

                elements = [x.strip() for x in line.split(',')]

                if len(elements) < 2:
                    print(f"error parsing line {row}: expected at least 2 columns")
                    sys.exit(1)

                try:
                    current_time = float(elements[0])
                except ValueError:
                    print(f"error parsing timestamp on row {row}: {elements[0]}")
                    sys.exit(1)

                hex_string = elements[1]
                if not hex_string.startswith("0x"):
                    print(f"error: expected HEX formatting on row {row}.")
                    sys.exit(1)

                try:
                    value = int(hex_string[2:], 16)
                except ValueError:
                    print(f"error: parse failure on row {row}")
                    print(f"unknown value: {hex_string}")
                    sys.exit(1)

                if value > 255 or value < 0:
                    print(f"error: only 8 bit numbers are supported. value {value} out of range on row {row}")
                    sys.exit(1)

                if output_format == 'binary':
                    writer.write(bytes([value]))
                else:
                    if last_time is not None and (current_time - last_time) > time_sep_s:
                        writer.write('\n')
                    
                    writer.write(f"{value:02X}")
                    last_time = current_time

            if output_format == 'text':
                writer.write('\n')

        print(f"Finished! {row - 1} rows processed")

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
