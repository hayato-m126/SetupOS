# Hyper-V

Windows搭載の機能でハイパーバイザ型のVMが作れる。
WSLと共存できる。WSLを入れた状態ではVirtualBoxは動作が遅くて使えない。

## UEFI

ubuntuを入れるとき、UEFIが設定がデフォルトで`Microsoft Windows`になっている。
この状態だと起動しない。画像のようなエラーがでる

![Hyper-V UEFI error](./pic/hyper-v-uefi-error.png)

設定を`Microsoft UEFI 証明期間`に変更すると起動する

![Hyper-V setting](./pic/hyper-v-secure-boot.png)

## 削除

以下にディスクが残こり続けるので削除する

```shell
C:\ProgramData\Microsoft\Windows\Virtual Hard Disks
```

## 拡張セッション

VirtualBoxのGuestAdditionsのようなもの
Ubuntuがゲストの場合うまく機能しない。
