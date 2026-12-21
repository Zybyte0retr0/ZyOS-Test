"""Lê um arquivo de texto de um disco virtual ZyFS. Nunca altera o disco."""
import argparse
from pathlib import Path
from struct import unpack_from
from zlib import crc32


def read_volume(path):
    if path.suffix.lower() != '.img' or not path.is_file() or path.stat().st_size != 1048576:
        raise ValueError('Esperado um arquivo .img ZyFS de 1 MiB.')
    data = path.read_bytes()
    magic = 0x3153595A
    if unpack_from('<IIII',data) != (magic,0x5a594f53,2048,crc32(data[:12])):
        raise ValueError('Assinatura do ZyFS inválida.')
    banks = []
    for start in (512,129*512):
        h = data[start:start+512]
        body = data[start+512:start+512+49448]
        sign, generation, crc, check = unpack_from('<IIII', h)
        if not generation or sign != magic or crc32(body) != crc or check != crc32(h[:12]):
            continue
        count, prefs = unpack_from('<II',body)
        if count < 1 or count > 12:
            continue
        schema, actual, seq = unpack_from('<III',h,112)
        if schema and (schema != 0x31444d5a or actual != crc32(h[120:412])):
            continue
        records = {}
        for i in range(count):
            name, length, buf = unpack_from('<20sI4096s',body,8+i*4120)
            if name[-1] or not name[0] or length>4096 or (not length and buf[-1]):
                break
            name = name.split(b'\0')[0].decode('utf-8')
            mid, rev, created, updated, parent, directory = (unpack_from('<6I',h,124+24*i)
                if schema else (i+1,1,0,0,0,0))
            if (name in records or not mid or not rev or directory > 1 or
                (schema and mid > seq) or (directory and (length or buf[0]))):
                break
            records[name] = dict(id=mid,revision=rev,created=created,updated=updated,
                parent=parent,directory=bool(directory),binary=bool(length),
                data=buf[:length] if length else buf.split(b'\0')[0])
        if len(records)!=count:
            continue
        parents={v['id']:v['parent'] for v in records.values() if v['directory']}
        valid=len({v['id'] for v in records.values()})==count
        for v in records.values():
            parent=v['parent']
            for _ in range(count):
                if not parent: break
                parent=parents.get(parent,-1)
            else: valid=False
        if valid: banks.append((generation,prefs,records))
    if not banks:
        raise ValueError('Nenhum banco ZyFS gravado e íntegro.')
    return max(banks, key=lambda item:item[0])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('volume',type=Path)
    parser.add_argument('nome')
    parser.add_argument('saida',type=Path)
    args=parser.parse_args()
    try:
        record=read_volume(args.volume)[2].get(args.nome)
        if not record or record['binary'] or record['directory']:
            raise ValueError('Escolha o nome de um documento do volume.')
        if args.saida.suffix.lower()!='.txt':
            raise ValueError('Use um arquivo .txt novo como destino.')
        record['data'].decode('utf-8')
        with args.saida.open('xb') as out:
            out.write(record['data'])
        print('Um documento exportado em UTF-8.')
    except (ValueError,OSError) as error:
        parser.error(str(error))
