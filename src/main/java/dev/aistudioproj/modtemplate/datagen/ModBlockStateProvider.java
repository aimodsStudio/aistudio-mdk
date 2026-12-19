package dev.aistudioproj.modtemplate.datagen;

import dev.aistudioproj.modtemplate.ModTemplate;
import net.minecraft.data.PackOutput;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.client.model.generators.BlockStateProvider;
import net.minecraftforge.common.data.ExistingFileHelper;
import net.minecraftforge.registries.RegistryObject;

/** Генерирует blockstates и модели блоков (assets/<modid>/blockstates, models/block, models/item). */
public class ModBlockStateProvider extends BlockStateProvider {
    public ModBlockStateProvider(PackOutput output, ExistingFileHelper existingFileHelper) {
        super(output, ModTemplate.MODID, existingFileHelper);
    }

    @Override
    protected void registerStatesAndModels() {
        // Примеры (текстура должна лежать в assets/<modid>/textures/block/<имя>.png):
        // blockWithItem(ModBlocks.EXAMPLE_BLOCK);
    }

    /** Простой кубический блок с одной текстурой + модель предмета-блока. */
    protected void blockWithItem(RegistryObject<Block> block) {
        simpleBlockWithItem(block.get(), cubeAll(block.get()));
    }
}
