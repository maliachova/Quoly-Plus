#!/bin/bash
set -e
cd ~/Mining-Idioms/ASTExtractor-master; mvn install;
cd ~/Thesis-2025; source venv/bin/activate;

CSV=~/Mining-Idioms/dataset_creation/repos3000Java.csv
while IFS=';' read -r repo_url _; do
    repo_name=$(basename "$repo_url" .git)
    clean_url=$(echo "$repo_url" | sed 's|https://github.com/||')
    clean_url=${clean_url//\//_}
    avro_file=~/Thesis-2025/avro/avro-format/${clean_url}.avro

    if [ -f "$avro_file" ]; then
        echo "Avro file exists for $repo_name, skipping..."
        continue
    fi

    echo "Cloning $repo_url"
    cd ~/Mining-Idioms
    python3 s1_git_clone_repos.py "$repo_url"
    echo "Processing $repo_url"
    python3 s2_save_blocks.py
    echo "Cleaning up $repo_url"
    cd -
    rm -rf ~/Dataset/*
    cd ~/Thesis-2025
    echo "Fixing the .csv format for use"
    python3 csv-handling/format_repair.py


    formatted_file=~/csv_formatted/BlocksOfCode_"$clean_url"_formatted.txt
    if [ ! -s "$formatted_file" ]; then
        echo "Formatted file is empty: $formatted_file, skipping all subsequent processing for $repo_name"
        rm -rf ~/csv_formatted/BlocksOfCode_"$clean_url"_formatted.txt
        continue
    fi

    echo "Duplicate Check"
    python3 funsi-main/comp.py
    echo "Quality Analysis"
    cd ~/new-java-analyzer
    methods_file=~/analysis/"$clean_url"_methods.txt
    if [ -f "$methods_file" ]; then
        node ~/new-java-analyzer/index.js "$methods_file" ~/analysis/json/"$clean_url".json
        cd ~/Thesis-2025
        python3 avro/analysis_helper.py
    else
        echo "Methods file not found: $methods_file, skipping Quality Analysis"
        cd ~/Thesis-2025
    fi
    echo "Functional Assessment"
    python3 funsi-main/fun_assess.py
    echo "Iterative Clustering"
    python3 funsi-main/iterative_clustering.py
    echo "Updating .avro file"
    python3 avro/avro_formatting.py
    echo "Finished processing $repo_url"
    cd ~/
done < "$CSV"