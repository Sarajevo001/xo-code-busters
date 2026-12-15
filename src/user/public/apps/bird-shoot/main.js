import { StartScene } from './scenes/start-scene.js';
import { GameScene } from './scenes/game-scene.js';
import { GameOverScene } from './scenes/gameover-scene.js';
import { ClearScene } from './scenes/clear-scene.js';

new Phaser.Game({
    type: Phaser.AUTO,
    width: 720,
    height: 480,
    backgroundColor: '#fdf6e3',
    physics: {
        default: 'matter',
        matter: { gravity: { y: 1 } },
    },
    scene: [StartScene, GameScene, GameOverScene, ClearScene],
});