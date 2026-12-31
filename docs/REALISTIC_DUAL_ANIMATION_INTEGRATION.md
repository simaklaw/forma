# FitPulse — интеграция реалистичных анимаций: контракт продукта

**Принятое направление:** реалистичные модели; male/female presentation; оба формата — MP4 для немедленной демонстрации и GLB для отдельного интерактивного 3D viewer.

## Текущее состояние

- Экран `ExerciseDetailModal` уже выбирает видео, постер и GIF через `exerciseMedia` / `exerciseMediaSelection`.
- `ExerciseVideo` использует `expo-video`; это действующий путь для MP4.
- В `exerciseMedia.ts` есть profile-specific MP4/poster для pushup и pullup, а также общий набор ключей для видео.
- Это не означает, что все назначения проверены по технике. Существующая инвентаризация указывает на отсутствие новых одобренных анимаций и на прежние ошибочные повторные назначения похожим упражнениям.
- Текущий мобильный путь не является GLB viewer. Не добавлять GLB в Metro require и не считать, что Expo Video может его показать.

## Принципы интеграции

1. Stable exercise ID — единственный ключ связи каталога и медиа. Не сопоставлять по приблизительному имени, переводу или похожему движению.
2. Variant выбирается по профилю пользователя (male/female) с явным безопасным fallback. Не подменять отсутствие варианта клипом другой техники.
3. MP4 остаётся основным и первым поддерживаемым способом демонстрации до готовности 3D viewer.
4. GLB публикуется в отдельном versioned asset manifest и загружается/показывается через изолированный viewer-компонент после проверки совместимости Expo/React Native, Android GPU и размера bundle.
5. Отсутствующий или не одобренный ассет показывает честный fallback с текстовыми cues; чужой ролик не подставлять.
6. Никаких изменений таймера, истории, плана, сохранения подходов или статистики в рамках интеграции медиа.

## Контракт manifest (предлагаемая форма)

```json
{
  "schemaVersion": 1,
  "exerciseId": "stable-exercise-id",
  "variant": "male",
  "status": "human_approved",
  "version": "1.0.0",
  "video": {
    "uri": "/exercises/<id>-male.mp4",
    "poster": "/exercises/<id>-male.png",
    "fps": 30,
    "durationSeconds": 4.0,
    "sha256": "<sha256>"
  },
  "model3d": {
    "uri": "/exercises/3d/<id>-male.glb",
    "sha256": "<sha256>",
    "skeletonProfile": "fitpulse-realistic-v1"
  },
  "source": {
    "motion": "<source-and-revision>",
    "model": "<source-and-revision>",
    "license": "<license-id-or-documentation>",
    "attribution": "<required-attribution>"
  }
}
```

Это целевой контракт, не описание уже существующих файлов. Поля без подтверждённых значений нельзя заполнять догадками.

## Этапы реализации

### Этап A — аудит (без изменения поведения приложения)
- Сверить stable IDs домашнего/зального планов и импортированного каталога с реальными media keys.
- Проверить физическое наличие файлов, manifest, Metro static require и symlink targets.
- Разделить: точное упражнение, только похожий паттерн, неизвестное/конфликтное соответствие.
- Зафиксировать текущий playback baseline и размеры APK/AAB.

### Этап B — MP4 пилот
- Принимать новые ролики только после проверки male/female пар и technique review.
- Использовать текущий `ExerciseVideo` и статические Metro requires по действующему шаблону.
- Добавить тесты разрешения ассетов: точный ID, variant, отсутствие клипа, отсутствие неправильного fallback.
- Не менять рабочие назначения массово без проверки содержимого каждого клипа.

### Этап C — GLB viewer
- Отдельно выбрать и испытать React Native/Expo-совместимый GLB runtime на Android.
- Проверить skinned mesh, animation clips, текстуры, touch controls, pause/resume, lifecycle, low-memory и GPU fallback.
- Сначала загрузка по требованию, не включать всю 3D библиотеку в базовый JS bundle.
- Если viewer не доступен или GLB отсутствует — MP4 продолжает работать.

### Этап D — расширение каталога
- Расширять библиотеку по семействам движения, но выдавать отдельный asset для каждой техники/варианта, когда различаются setup, оборудование, амплитуда или контакт.
- Сохранять отдельный review status для каждого exercise ID и каждого пола презентации.
- CI проверяет структуру и целостность; человек утверждает технику.

## Первый релизный пилот

1. Перепроверить текущие pull-up и push-up профили как контрольные.
2. Добавить bodyweight squat и forward/reverse lunge как два новых разных паттерна.
3. Для каждого — male/female MP4 и GLB, posters, hashes, license/source manifest и review evidence.
4. Выпустить интеграцию сначала с MP4; включить GLB viewer только после отдельного Android smoke/performance test.

## Definition of Done

- Нет неверных повторных назначений похожим упражнениям.
- Каждый опубликованный asset имеет stable ID, variant, source/license, hash и approval status.
- Видео открывается, корректно ставится на паузу и не ломает экран упражнения.
- GLB viewer не влияет на существующий video fallback.
- Проверены оба профиля, включая отсутствие одного варианта.
- Прошли targeted tests, type-check/lint и Android build/реальное устройство.
