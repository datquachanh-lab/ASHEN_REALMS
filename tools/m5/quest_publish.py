"""Publish pristine region payloads that were copied to the disposable Paper run."""
from quest_paper import validate,rows,pf,dst,base,read,source,Path,json
from quest_edition import ROOT,ZipFile,ZIP_DEFLATED,digest
from zipfile import ZipInfo

def publish():
    validate()
    proof=read(dst/'checked.json')
    assert all(pf.sha(dst/k)==v for k,v in proof['sha256'].items())
    assert len(proof['sites'])==19 and all(k.endswith('ray=target') for k in proof['sites'])
    log=(dst/'paper.log').read_text(errors='replace')
    assert 'All dimensions are saved' in log
    folder=ROOT/'heritage01'
    folder.mkdir(exist_ok=False)
    info=['# M5 · Bảy tuyến di sản','',
          '[Bản đồ](../index.html) · [Điểm tương tác trên Paper](paper.json) · [Đường đi và mã SHA-256](manifest.json) · [Cơ chế](../../m4/HERITAGE.md)','',
          'Bộ thử Java 1.21.4. Mỗi ZIP chứa đủ 36 tệp region của một world. Giải nén vào thư mục riêng khi máy chủ thử đã dừng. Giữ đúng tên thư mục từng tầng. Cần môi trường M4 riêng để chạy nhiệm vụ. Không kèm level.dat, plugin hoặc dữ liệu người chơi. Không chép vào world đang dùng, không ghép với schematic cũ.','',
          '| Tầng | Map | Mốc | Tuyến đi | SHA-256 ZIP |','|---|---|---:|---:|---|']
    for q,old in zip(rows,read(ROOT/'seven.json')):
        n=q['floor']
        assert old['regions_sha256']==q['original']
        name=source(n)['name']
        target=folder/(q['world']+'.zip')
        with ZipFile(target,'x') as z:
            for k,v in sorted(q['files'].items()):
                data=(base/k).read_bytes()
                assert digest(data)==v
                z.writestr(ZipInfo(k),data,compress_type=ZIP_DEFLATED,compresslevel=5)
        with ZipFile(target) as z:
            assert len(z.namelist())==36 and {k:digest(z.read(k)) for k in z.namelist()}==q['files']
        q['zip']=target.name
        q['sha256']=pf.sha(target)
        info.append(f"| {n} | [{name}]({target.name}) | {len(q['sites'])} | {len(q['walks'])} | `{q['sha256']}` |")
    info+=['','## Phạm vi kiểm chứng','',
        'Paper localhost đọc 19/19 mốc trên bảy world cùng phiên. Từ ô liền cạnh, tia ngắm cao 1,62 khối chạm đúng mốc. Sau khi dừng sạch, bộ dò đường tái hiện đủ 528 tuyến và các chặng di sản. Đây là phép tìm đường trên khối, chưa đo nhịp chạy 600 tick của Drakari hay thao tác nhấp thật. Tầng 4 có một bục nhận nhiệm vụ, chưa thử hạ Mammoth Brute bằng client.','',
        'Tầng 1, 3 và 4 có một ngoại lệ mỗi tầng ở vị trí bục nhận nhiệm vụ. Bục chiếm một ô thuộc khoảng trống quảng trường M4. Đường đi đã kiểm vòng qua bục. Các số đo hình học và sinh quái của bản cũ chỉ áp dụng cho bản cũ. Tầng 5–7 giữ nguyên nội dung region đã duyệt kỹ thuật.','',
        'Bản thử dùng JAR M4 trước thay đổi nhãn quê hương. Sandbox offline không lấy được khóa Yggdrasil. Chưa nghiệm thu online, tải hoặc production. RELEASE HOLD.','',
        '| Tầng | Khối | X Y Z | Ô đứng đã kiểm |','|---|---|---|---|']
    for q in rows:
        for (x,y,z,m),leg in zip(q['sites'],q['quest']):
            info.append(f"| {q['floor']} | {m} | {x} {y} {z} | {' '.join(map(str,leg['end']))} |")
    assert sum(len(q['walks']) for q in rows)==528
    proof['log_excerpt']=[s for s in log.splitlines() if 'frame-end sites=' in s or 'All dimensions are saved' in s or ' ERROR]' in s]
    for name,data in [('paper',proof),('manifest',rows)]:
        (folder/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    (folder/'README.md').write_text('\n'.join(info)+'\n',encoding='utf8')
    print('worlds',len(rows),'sites',len(proof['sites']),'routes',sum(len(q['walks']) for q in rows))
if __name__=='__main__':publish()
