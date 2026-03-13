# Расширение системного NVMe до RAID1 (Bear_Core_LP)

Документация по миграции системы с одного NVMe-диска на зеркало RAID1 с использованием второго NVMe. Выполняется из Live Ubuntu.

**Требования:** флешка с Ubuntu Desktop 24.04 LTS.

---

## Подготовка (Live Ubuntu)

### 0. Загрузка в Live Ubuntu

1. Загрузиться с флешки Ubuntu Desktop 24.04 LTS.
2. В меню выбрать **Try Ubuntu**.
3. Открыть **Terminal**.

---

### 1. Проверить имена дисков

```bash
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,FSTYPE
```

Ожидаемая картина:

- `nvme0n1` — 931.5G, disk (пустой, будет размечаться)
- `nvme1n1` — 931.5G, disk (текущая система)
  - `nvme1n1p1` — 1G, part, vfat (EFI)
  - `nvme1n1p2` — 930G, part, ext4 (root)
- Остальные диски (sda, sdb, sdc, sdd) — по необходимости

---

### 2. Перейти в root

```bash
sudo -i
```

---

### 3. Полностью разметить пустой nvme0n1

**ВНИМАНИЕ:** стираются только данные на `nvme0n1`.

```bash
sgdisk -Z /dev/nvme0n1
sgdisk -n 1:0:+1G -t 1:EF00 -c 1:"EFI" /dev/nvme0n1
sgdisk -n 2:0:0   -t 2:FD00 -c 2:"mdroot" /dev/nvme0n1
partprobe /dev/nvme0n1
```

Проверка:

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE /dev/nvme0n1
```

---

### 4. Создать degraded RAID1 только на новом NVMe

```bash
mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/nvme0n1p2 missing --metadata=1.2
```

Проверка:

```bash
cat /proc/mdstat
```

---

### 5. Форматировать новый RAID и новый EFI

```bash
mkfs.ext4 -F /dev/md0
mkfs.vfat -F32 /dev/nvme0n1p1
```

---

### 6. Смонтировать новый root, старый root и старый EFI

```bash
mount /dev/md0 /mnt
mkdir -p /mnt/src
mkdir -p /mnt/boot/efi
mkdir -p /mnt/old-efi

mount -o ro /dev/nvme1n1p2 /mnt/src
mount /dev/nvme0n1p1 /mnt/boot/efi
mount -o ro /dev/nvme1n1p1 /mnt/old-efi
```

---

### 7. Скопировать систему на RAID

```bash
rsync -aHAXx --info=progress2 \
  --exclude=/dev/* \
  --exclude=/proc/* \
  --exclude=/sys/* \
  --exclude=/run/* \
  --exclude=/tmp/* \
  --exclude=/mnt/* \
  --exclude=/media/* \
  --exclude=/lost+found \
  /mnt/src/ /mnt/
```

---

### 8. Скопировать содержимое старого EFI на новый EFI

```bash
rsync -aHAX /mnt/old-efi/ /mnt/boot/efi/
```

---

### 9. Подготовить chroot

```bash
mkdir -p /mnt/dev /mnt/proc /mnt/sys /mnt/run
mount --rbind /dev  /mnt/dev
mount --rbind /proc /mnt/proc
mount --rbind /sys  /mnt/sys
mount --rbind /run  /mnt/run
```

Проверка EFI (опционально):

```bash
ls /sys/firmware/efi/efivars >/dev/null 2>&1 && echo EFI_OK
```

---

### 10. Войти в новую систему

```bash
chroot /mnt /bin/bash
```

---

### 11. Установить mdadm и GRUB в chroot

```bash
apt update
apt install -y mdadm grub-efi-amd64 shim-signed
```

Если `apt update` не работает — настроить сеть в Live-сессии, затем снова выполнить `chroot /mnt /bin/bash` и команды выше.

---

### 12. Записать правильный /etc/fstab

Получить UUID:

```bash
ROOTUUID=$(blkid -s UUID -o value /dev/md0)
EFIUUID=$(blkid -s UUID -o value /dev/nvme0n1p1)

echo "$ROOTUUID"
echo "$EFIUUID"
```

Бэкап и новый fstab:

```bash
cp /etc/fstab /etc/fstab.bak
cat > /etc/fstab <<EOF
UUID=$ROOTUUID / ext4 defaults 0 1
UUID=$EFIUUID /boot/efi vfat umask=0077 0 1
EOF
```

Проверка:

```bash
cat /etc/fstab
```

---

### 13. Записать конфиг mdadm

```bash
mkdir -p /etc/mdadm
mdadm --detail --scan > /etc/mdadm/mdadm.conf
cat /etc/mdadm/mdadm.conf
```

---

### 14. Обновить initramfs

```bash
update-initramfs -u -k all
```

---

### 15. Установить GRUB на новый EFI (nvme0n1p1)

```bash
grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=ubuntu --recheck
update-grub
```

---

### 16. Установить GRUB и на старый EFI (nvme1n1p1)

Смонтировать старый EFI в chroot:

```bash
mkdir -p /boot/efi2
mount /dev/nvme1n1p1 /boot/efi2
```

Установить GRUB на второй диск:

```bash
grub-install --target=x86_64-efi --efi-directory=/boot/efi2 --bootloader-id=ubuntu --recheck --no-nvram
```

Синхронизировать содержимое EFI:

```bash
rsync -a /boot/efi/ /boot/efi2/
```

---

### 17. Выйти из chroot и размонтировать

```bash
exit
```

В Live-сессии:

```bash
umount -R /mnt/boot/efi2 2>/dev/null || true
umount -R /mnt/dev
umount -R /mnt/proc
umount -R /mnt/sys
umount -R /mnt/run
umount /mnt/old-efi
umount /mnt/src
umount /mnt/boot/efi
umount /mnt
```

---

## Устранение неполадок: EFI и fstab (в chroot)

Если после шагов 1–16 загрузка не удаётся или в chroot выясняется, что EFI/fstab настроены неверно — выполнить по порядку.

**Все команды ниже — внутри chroot** (после `chroot /mnt /bin/bash`), если вы уже вышли — снова смонтировать root и bind-монтирования, затем снова `chroot /mnt /bin/bash`.

---

#### 1. Проверить EFI-раздел

```bash
blkid /dev/nvme0n1p1
lsblk -f /dev/nvme0n1
```

Нужно убедиться, что `nvme0n1p1` виден как **vfat** с UUID в формате `BCFE-5096` (без дефисов в середине — это нормально для vfat).

---

#### 2. Если UUID есть — подставить его в fstab

Если `blkid` показывает что-то вроде:

```text
/dev/nvme0n1p1: UUID="BCFE-5096" BLOCK_SIZE="512" TYPE="vfat" PARTLABEL="EFI" ...
```

то выполнить:

```bash
EFIUUID=$(blkid -s UUID -o value /dev/nvme0n1p1)
ROOTUUID=$(blkid -s UUID -o value /dev/md0)

cat > /etc/fstab <<EOF
UUID=$ROOTUUID / ext4 defaults 0 1
UUID=$EFIUUID /boot/efi vfat umask=0077 0 1
EOF

cat /etc/fstab
```

Либо подставить UUID вручную (как в вашем случае):

```bash
cat > /etc/fstab <<EOF
UUID=5ec8bf9a-69aa-40d7-b842-131b90dd9e00 / ext4 defaults 0 1
UUID=BCFE-5096 /boot/efi vfat umask=0077 0 1
EOF

cat /etc/fstab
```

Должно получиться ровно две строки (с вашими UUID root и EFI).

---

#### 3. Если blkid /dev/nvme0n1p1 ничего не показывает

EFI-раздел нужно переформатировать.

Убедиться, что `/boot/efi` не смонтирован:

```bash
umount /boot/efi 2>/dev/null || true
```

Пересоздать FAT32 и смонтировать:

```bash
mkfs.vfat -F32 /dev/nvme0n1p1
mount /dev/nvme0n1p1 /boot/efi
blkid /dev/nvme0n1p1
```

Затем снова подставить UUID в fstab:

```bash
EFIUUID=$(blkid -s UUID -o value /dev/nvme0n1p1)
ROOTUUID=$(blkid -s UUID -o value /dev/md0)

cat > /etc/fstab <<EOF
UUID=$ROOTUUID / ext4 defaults 0 1
UUID=$EFIUUID /boot/efi vfat umask=0077 0 1
EOF

cat /etc/fstab
```

После переформатирования EFI нужно заново установить GRUB на этот раздел (шаг 4).

---

#### 4. После исправления fstab

```bash
update-initramfs -u -k all
grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=ubuntu --recheck
update-grub
```

---

#### 5. Контроль перед reboot

Проверить вывод:

```bash
cat /etc/fstab
blkid /dev/nvme0n1p1
grub-probe /
```

- В fstab должны быть корректные UUID для `/` и `/boot/efi`.
- У `nvme0n1p1` должен быть TYPE="vfat" и UUID.
- `grub-probe /` должен завершиться без ошибки — тогда загрузка с этого root ожидаемо сработает.

Не перезагружаться, пока не будет нормального UUID для `/boot/efi` и успешного `grub-probe /`.

---

#### 6. Выход из chroot и размонтирование

```bash
exit
```

В Live-сессии:

```bash
umount -R /mnt/dev
umount -R /mnt/proc
umount -R /mnt/sys
umount -R /mnt/run
umount /mnt/boot/efi
umount /mnt
```

Если какой-то каталог «busy»:

```bash
umount -l /mnt/boot/efi
umount -l /mnt
```

---

#### 7. Перезагрузка

```bash
reboot
```

В Boot Menu/BIOS выбрать загрузку с **nvme0n1**.

---

#### 8. После первой загрузки в систему

Сразу проверить:

```bash
mount | grep ' / '
cat /proc/mdstat
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT
```

Ожидается: `/` смонтирован с `md0`, массив в состоянии degraded `[U_]`. Дальше — шаги 19–28 (добавить второй диск в зеркало, второй EFI/GRUB и финальная проверка).

---

### 18. Перезагрузка

```bash
reboot
```

В BIOS/Boot Menu выбрать загрузку с NVMe (предпочтительно с `nvme0n1`).

---

## После первой загрузки в систему

Система загружается с `/dev/md0`, root уже на RAID1, массив в состоянии degraded: `[U_]`. Второй диск `nvme1n1p2` ещё не в зеркале. Осталось добавить его в массив, дождаться синхронизации и поставить загрузчик на второй EFI.

---

### 19. Проверить, что root на RAID

```bash
mount | grep ' / '
cat /proc/mdstat
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT
```

Ожидается: `/` смонтирован с `md0`, массив `[U_]`.

---

### 20. Тип раздела nvme1n1p2 (Linux RAID)

Проверить текущий тип:

```bash
sudo sgdisk -p /dev/nvme1n1
```

У раздела `nvme1n1p2` должен быть тип **Linux RAID (FD00)**. Если нет или не уверены — задать явно:

```bash
sudo sgdisk -t 2:FD00 /dev/nvme1n1
sudo partprobe /dev/nvme1n1
```

---

### 21. Очистить старые сигнатуры и добавить nvme1n1p2 в зеркало

**ВНИМАНИЕ:** это стирает старую одиночную установку на `nvme1n1p2` (данные уже на RAID).

Очистить суперблок и подпись ФС:

```bash
sudo mdadm --zero-superblock --force /dev/nvme1n1p2 || true
sudo wipefs -a /dev/nvme1n1p2
```

Добавить раздел в массив:

```bash
sudo mdadm --add /dev/md0 /dev/nvme1n1p2
```

Проверка:

```bash
cat /proc/mdstat
```

Должно начаться восстановление (resync).

---

### 22. Наблюдать за синхронизацией

```bash
watch cat /proc/mdstat
```

Дождаться состояния **`[UU]`**, затем выйти: **Ctrl+C**.

---

### 23. Обновить конфиг mdadm и initramfs

После перехода массива в `[UU]`:

```bash
sudo mdadm --detail --scan | sudo tee /etc/mdadm/mdadm.conf
sudo update-initramfs -u -k all
```

---

### 24. Подготовить второй EFI (nvme1n1p1)

Сейчас `nvme1n1p1` — старый EFI. Его проще заново отформатировать и записать туда актуальный GRUB.

Форматирование:

```bash
sudo mkfs.vfat -F32 /dev/nvme1n1p1
```

Монтирование:

```bash
sudo mkdir -p /boot/efi2
sudo mount /dev/nvme1n1p1 /boot/efi2
```

---

### 25. Установить GRUB на второй NVMe

```bash
sudo grub-install --target=x86_64-efi --efi-directory=/boot/efi2 --bootloader-id=ubuntu --recheck --no-nvram
```

Синхронизировать содержимое EFI с основного раздела:

```bash
sudo rsync -a /boot/efi/ /boot/efi2/
```

Обновить конфиг GRUB:

```bash
sudo update-grub
```

---

### 26. Проверка массива и разметки

```bash
cat /proc/mdstat
sudo mdadm --detail /dev/md0
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT
```

Ожидаемый результат:

- `md0` (raid1), внутри: `nvme0n1p2`, `nvme1n1p2`
- Состояние массива: **`[UU]`**

---

### 27. Размонтировать второй EFI

```bash
sudo umount /boot/efi2
```

---

### 28. Финальная проверка загрузки (опционально)

Один раз перезагрузиться и убедиться, что система стартует нормально. В Boot Menu при желании можно проверить загрузку с **nvme1n1** (второй диск).

---

### Кратко: команды подряд

После первой загрузки с RAID-root (массив ещё `[U_]`), выполнить по порядку:

```bash
sudo sgdisk -t 2:FD00 /dev/nvme1n1
sudo partprobe /dev/nvme1n1

sudo mdadm --zero-superblock --force /dev/nvme1n1p2 || true
sudo wipefs -a /dev/nvme1n1p2

sudo mdadm --add /dev/md0 /dev/nvme1n1p2
cat /proc/mdstat
watch cat /proc/mdstat
```

После появления **`[UU]`** (Ctrl+C):

```bash
sudo mdadm --detail --scan | sudo tee /etc/mdadm/mdadm.conf
sudo update-initramfs -u -k all

sudo mkfs.vfat -F32 /dev/nvme1n1p1
sudo mkdir -p /boot/efi2
sudo mount /dev/nvme1n1p1 /boot/efi2

sudo grub-install --target=x86_64-efi --efi-directory=/boot/efi2 --bootloader-id=ubuntu --recheck --no-nvram
sudo rsync -a /boot/efi/ /boot/efi2/
sudo update-grub

sudo umount /boot/efi2
```

---

## Несовпадение размеров разделов (p2 на втором диске меньше)

Если при добавлении `nvme1n1p2` в зеркало возникает ошибка или массив не принимает диск — часто причина не в RAID и не в моделях дисков, а в **разной разметке**: на втором NVMe границы разделов не совпадают с первым.

**Пример:** на `nvme0n1` p1 заканчивается на секторе 2099199, p2 начинается с 2099200; на `nvme1n1` p1 заканчивается на 2203647, p2 начинается с 2203648 — то есть EFI на втором диске больше, а p2 меньше, и mdadm отказывается добавить такой раздел в зеркало.

**Решение:** скопировать GPT-разметку с `nvme0n1` на `nvme1n1`, заново создать EFI на втором диске и добавить p2 в зеркало.

---

### 1. Скопировать разметку с nvme0n1 на nvme1n1

**ВНИМАНИЕ:** все данные на `nvme1n1` будут перезаписаны разметкой (данные root уже на RAID).

```bash
sudo sgdisk -R=/dev/nvme1n1 /dev/nvme0n1
sudo sgdisk -G /dev/nvme1n1
sudo partprobe /dev/nvme1n1
```

Проверка:

```bash
sudo sgdisk -p /dev/nvme1n1
```

У `nvme1n1` должно стать так же, как у `nvme0n1`: p1 ≈ 1024 MiB (EFI), p2 — большой раздел типа FD00.

---

### 2. Очистить сигнатуры на втором системном разделе

```bash
sudo mdadm --zero-superblock --force /dev/nvme1n1p2 || true
sudo wipefs -a /dev/nvme1n1p2
```

---

### 3. Добавить второй NVMe в зеркало

```bash
sudo mdadm --add /dev/md0 /dev/nvme1n1p2
cat /proc/mdstat
```

---

### 4. Наблюдать синхронизацию

```bash
watch cat /proc/mdstat
```

Дождаться состояния **`[UU]`**, затем **Ctrl+C**.

---

### 5. Сохранить конфиг mdadm и обновить initramfs

```bash
sudo mdadm --detail --scan | sudo tee /etc/mdadm/mdadm.conf
sudo update-initramfs -u -k all
```

---

### 6. Сделать EFI на втором NVMe

Разметку переписали — EFI на втором диске нужно заново отформатировать:

```bash
sudo mkfs.vfat -F32 /dev/nvme1n1p1
sudo mkdir -p /boot/efi2
sudo mount /dev/nvme1n1p1 /boot/efi2
```

---

### 7. Установить GRUB на второй диск

```bash
sudo grub-install --target=x86_64-efi --efi-directory=/boot/efi2 --bootloader-id=ubuntu --recheck --no-nvram
sudo rsync -a /boot/efi/ /boot/efi2/
sudo update-grub
```

---

### 8. Размонтировать второй EFI

```bash
sudo umount /boot/efi2
```

---

### 9. Финальная проверка

```bash
cat /proc/mdstat
sudo mdadm --detail /dev/md0
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT
```

Ожидается: `/` на md0, md0 = raid1 с `nvme0n1p2` и `nvme1n1p2`, состояние **`[UU]`**.

---

### Кратко: команды при несовпадении разметки

```bash
sudo sgdisk -R=/dev/nvme1n1 /dev/nvme0n1
sudo sgdisk -G /dev/nvme1n1
sudo partprobe /dev/nvme1n1
sudo sgdisk -p /dev/nvme1n1

sudo mdadm --zero-superblock --force /dev/nvme1n1p2 || true
sudo wipefs -a /dev/nvme1n1p2

sudo mdadm --add /dev/md0 /dev/nvme1n1p2
watch cat /proc/mdstat
```

После **`[UU]`** (Ctrl+C):

```bash
sudo mdadm --detail --scan | sudo tee /etc/mdadm/mdadm.conf
sudo update-initramfs -u -k all

sudo mkfs.vfat -F32 /dev/nvme1n1p1
sudo mkdir -p /boot/efi2
sudo mount /dev/nvme1n1p1 /boot/efi2

sudo grub-install --target=x86_64-efi --efi-directory=/boot/efi2 --bootloader-id=ubuntu --recheck --no-nvram
sudo rsync -a /boot/efi/ /boot/efi2/
sudo update-grub
sudo umount /boot/efi2
```

---

## Краткая схема до/после

| Этап        | nvme0n1              | nvme1n1                    |
|------------|----------------------|----------------------------|
| До миграции| пустой / не используется | p1: EFI, p2: root (система) |
| После шага 4–18 | p1: EFI, p2: в md0 (degraded) | без изменений (старая система) |
| После шагов 20–28 | p1: EFI, p2: в md0 | p1: EFI (GRUB), p2: в md0 (зеркало) |

Оба NVMe участвуют в RAID1 по разделам `p2`; загрузка возможна с любого диска через свой EFI-раздел.
